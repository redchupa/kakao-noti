"""Config flow — HA-native OAuth2 with multi-account and reauth support.

After successful OAuth we call /v2/user/me to get the Kakao user id.
- unique_id = kakao_user_id → prevents duplicate enrollment of the same account
- service_name = first unused name ('kakao_noti', 'kakao_noti_2', '_3'...)
"""
from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import TYPE_CHECKING, Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow

from .api import fetch_kakao_user_info
from .const import (
    CONF_KAKAO_USER_ID,
    CONF_NICKNAME,
    CONF_SERVICE_NAME,
    DEFAULT_SERVICE_NAME,
    DEFAULT_TIMEOUT,
    DOMAIN,
    KAKAO_SCOPE,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

_LOGGER = logging.getLogger(__name__)


def pick_unused_service_name(
    hass: HomeAssistant, exclude_entry_id: str | None = None
) -> str:
    """Return the first service name not used by any existing config entry."""
    used_names = {
        entry.data.get(CONF_SERVICE_NAME) or DEFAULT_SERVICE_NAME
        for entry in hass.config_entries.async_entries(DOMAIN)
        if entry.source != "ignore" and entry.entry_id != exclude_entry_id
    }
    if DEFAULT_SERVICE_NAME not in used_names:
        return DEFAULT_SERVICE_NAME
    index = 2
    while f"{DEFAULT_SERVICE_NAME}_{index}" in used_names:
        index += 1
    return f"{DEFAULT_SERVICE_NAME}_{index}"


class KakaoOAuth2FlowHandler(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN
):
    """OAuth2 flow handler — Kakao authorize → token → entry."""

    DOMAIN = DOMAIN
    VERSION = 1

    def __init__(self) -> None:
        """Initialize the Kakao OAuth2 config flow."""
        super().__init__()
        self._reauth_entry: ConfigEntry | None = None

    @property
    def logger(self) -> logging.Logger:
        return _LOGGER

    @property
    def extra_authorize_data(self) -> dict[str, Any]:
        return {"scope": KAKAO_SCOPE}

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Perform reauth upon an API authentication error."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm reauthentication dialog."""
        if user_input is None:
            return self.async_show_form(
                step_id="reauth_confirm",
                data_schema=vol.Schema({}),
            )
        return await self.async_step_user()

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> ConfigFlowResult:
        """Create the config entry or update an existing one during reauth."""
        access_token = data["token"]["access_token"]
        try:
            user_info = await fetch_kakao_user_info(
                self.hass, access_token, timeout=DEFAULT_TIMEOUT
            )
        except (aiohttp.ClientError, TimeoutError, ValueError, RuntimeError) as err:
            _LOGGER.error("kakao_noti: user/me 조회 실패 → %s", err)
            return self.async_abort(reason="oauth_failed")

        user_id = str(user_info["id"])
        nickname = (
            user_info.get("kakao_account", {})
            .get("profile", {})
            .get("nickname", "")
            or user_info.get("properties", {}).get("nickname", "")
        )

        await self.async_set_unique_id(user_id)

        if self.source == SOURCE_REAUTH:
            reauth_entry = self._reauth_entry or self.hass.config_entries.async_get_entry(
                self.context["entry_id"]
            )
            if reauth_entry is None:
                return self.async_abort(reason="oauth_failed")

            expected_user_id = reauth_entry.unique_id or reauth_entry.data.get(
                CONF_KAKAO_USER_ID
            )
            if expected_user_id and expected_user_id != user_id:
                return self.async_abort(reason="wrong_account")
            if not expected_user_id:
                self._abort_if_unique_id_configured()

            service_name = reauth_entry.data.get(
                CONF_SERVICE_NAME
            ) or pick_unused_service_name(
                self.hass, exclude_entry_id=reauth_entry.entry_id
            )
            updated_data = {
                **reauth_entry.data,
                **data,
                CONF_KAKAO_USER_ID: user_id,
                CONF_NICKNAME: nickname or reauth_entry.data.get(CONF_NICKNAME, ""),
                CONF_SERVICE_NAME: service_name,
            }
            return self.async_update_reload_and_abort(
                reauth_entry,
                unique_id=user_id,
                data=updated_data,
                reason="reauth_successful",
            )

        self._abort_if_unique_id_configured()

        service_name = pick_unused_service_name(self.hass)
        entry_data = {
            **data,
            CONF_KAKAO_USER_ID: user_id,
            CONF_NICKNAME: nickname,
            CONF_SERVICE_NAME: service_name,
        }

        title = (
            f"카카오 알림 — {nickname}"
            if nickname
            else f"카카오 알림 ({service_name})"
        )
        return self.async_create_entry(title=title, data=entry_data)
