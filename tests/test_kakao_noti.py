"""Unit tests for the Kakao Notify custom integration."""
from __future__ import annotations

import json
from pathlib import Path
import re
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
from aiohttp import RequestInfo
from multidict import CIMultiDict, CIMultiDictProxy
import pytest
from yarl import URL

from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_USER
from homeassistant.core import ServiceCall
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryNotReady,
    HomeAssistantError,
)
from homeassistant.helpers import config_entry_oauth2_flow

from custom_components.kakao_noti import async_setup_entry, async_unload_entry
from custom_components.kakao_noti.api import KakaoAPI, fetch_kakao_user_info
from custom_components.kakao_noti.config_flow import (
    KakaoOAuth2FlowHandler,
    pick_unused_service_name,
)
from custom_components.kakao_noti.const import (
    CONF_KAKAO_USER_ID,
    CONF_NICKNAME,
    CONF_SERVICE_NAME,
    DOMAIN,
)
from custom_components.kakao_noti.notify import KakaoNotifyEntity

COMPONENT_DIR = Path(__file__).resolve().parents[1] / "custom_components" / "kakao_noti"


def _client_response_error(status: int) -> aiohttp.ClientResponseError:
    req_info = RequestInfo(
        url=URL("https://kauth.kakao.com/oauth/token"),
        method="POST",
        headers=CIMultiDictProxy(CIMultiDict()),
        real_url=URL("https://kauth.kakao.com/oauth/token"),
    )
    return aiohttp.ClientResponseError(req_info, (), status=status, message="error")


class _FakeEntry:
    """Lightweight ConfigEntry stub matching Home Assistant's ConfigEntry interface."""

    def __init__(
        self,
        *,
        entry_id: str = "entry_1",
        user_id: str | None = "1001",
        nickname: str = "Alice",
        service_name: str = "kakao_noti",
        access_token: str = "tok_alice",
        source: str = SOURCE_USER,
    ) -> None:
        self.entry_id = entry_id
        self.domain = DOMAIN
        self.unique_id = user_id
        self.source = source
        self.title = f"카카오 알림 — {nickname}"
        self.data: dict = {
            "auth_implementation": DOMAIN,
            "token": {
                "access_token": access_token,
                "refresh_token": "ref_tok",
                "expires_in": 21599,
                "expires_at": 9999999999.0,
            },
            CONF_NICKNAME: nickname,
            CONF_SERVICE_NAME: service_name,
        }
        if user_id is not None:
            self.data[CONF_KAKAO_USER_ID] = user_id
        self._unload_callbacks: list = []
        self.async_start_reauth = MagicMock()

    def async_on_unload(self, func):
        self._unload_callbacks.append(func)
        return func

    def run_unload_callbacks(self) -> None:
        while self._unload_callbacks:
            cb = self._unload_callbacks.pop()
            cb()


class _FakeServices:
    def __init__(self) -> None:
        self._handlers: dict[tuple[str, str], object] = {}

    def async_register(self, domain: str, service: str, handler, schema=None) -> None:
        self._handlers[(domain, service)] = (handler, schema)

    def async_remove(self, domain: str, service: str) -> None:
        self._handlers.pop((domain, service), None)

    def has_service(self, domain: str, service: str) -> bool:
        return (domain, service) in self._handlers

    async def invoke(self, domain: str, service: str, data: dict) -> None:
        handler, schema = self._handlers[(domain, service)]
        validated = schema(data) if schema else data
        call = MagicMock(spec=ServiceCall)
        call.data = validated
        await handler(call)


class _FakeConfigEntries:
    def __init__(self) -> None:
        self._entries: dict[str, _FakeEntry] = {}
        self.async_forward_entry_setups = AsyncMock()
        self.async_unload_platforms = AsyncMock(return_value=True)
        self.async_schedule_reload = MagicMock()
        self.flow = SimpleNamespace(
            async_progress_by_handler=lambda *args, **kwargs: []
        )

    def add(self, entry: _FakeEntry) -> None:
        self._entries[entry.entry_id] = entry

    def remove(self, entry_id: str) -> None:
        self._entries.pop(entry_id, None)

    def async_entries(
        self,
        domain: str | None = None,
        include_ignore: bool = True,
        include_disabled: bool = True,
    ) -> list[_FakeEntry]:
        entries = list(self._entries.values())
        if domain is not None:
            entries = [e for e in entries if e.domain == domain]
        if not include_ignore:
            entries = [e for e in entries if e.source != "ignore"]
        return entries

    def async_get_entry(self, entry_id: str) -> _FakeEntry | None:
        return self._entries.get(entry_id)

    def async_get_known_entry(self, entry_id: str) -> _FakeEntry:
        entry = self._entries.get(entry_id)
        if entry is None:
            raise ValueError(f"Unknown entry_id {entry_id}")
        return entry

    def async_entry_for_domain_unique_id(
        self, domain: str, unique_id: str
    ) -> _FakeEntry | None:
        for entry in self._entries.values():
            if entry.domain == domain and entry.unique_id == unique_id:
                return entry
        return None

    def async_update_entry(
        self,
        entry: _FakeEntry,
        *,
        unique_id=None,
        title=None,
        data=None,
        options=None,
    ) -> bool:
        changed = False
        if unique_id is not None and str(unique_id) != str(entry.unique_id):
            entry.unique_id = unique_id
            changed = True
        if title is not None and title != entry.title:
            entry.title = title
            changed = True
        if data is not None and data != entry.data:
            entry.data = dict(data)
            changed = True
        return changed


def _make_hass() -> SimpleNamespace:
    return SimpleNamespace(
        data={},
        services=_FakeServices(),
        config_entries=_FakeConfigEntries(),
    )


class _FakeResponse:
    def __init__(self, status: int, body: str) -> None:
        self.status = status
        self._body = body

    async def text(self) -> str:
        return self._body

    async def json(self, content_type=None):
        return json.loads(self._body)

    async def __aenter__(self) -> _FakeResponse:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None


# ---------------------------------------------------------------------------
# 1. Setup error handling (ConfigEntryNotReady / ConfigEntryAuthFailed)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("exc", "expected_cls", "expected_key"),
    [
        (aiohttp.ClientConnectionError("boom"), ConfigEntryNotReady, "cannot_connect"),
        (TimeoutError(), ConfigEntryNotReady, "send_timeout"),
        (_client_response_error(500), ConfigEntryNotReady, "token_refresh_failed"),
        (_client_response_error(503), ConfigEntryNotReady, "token_refresh_failed"),
        (_client_response_error(400), ConfigEntryAuthFailed, "auth_failed"),
        (_client_response_error(401), ConfigEntryAuthFailed, "auth_failed"),
    ],
)
async def test_setup_token_validation_errors(
    exc: Exception,
    expected_cls: type[HomeAssistantError],
    expected_key: str,
) -> None:
    """Verify network/5xx raise ConfigEntryNotReady and 4xx raises ConfigEntryAuthFailed."""
    hass = _make_hass()
    entry = _FakeEntry()
    hass.config_entries.add(entry)

    mock_session = MagicMock()
    mock_session.async_ensure_token_valid = AsyncMock(side_effect=exc)

    with (
        patch(
            "custom_components.kakao_noti.config_entry_oauth2_flow.async_get_config_entry_implementation",
            AsyncMock(return_value=MagicMock()),
        ),
        patch(
            "custom_components.kakao_noti.config_entry_oauth2_flow.OAuth2Session",
            return_value=mock_session,
        ),
        pytest.raises(expected_cls) as err_info,
    ):
        await async_setup_entry(hass, entry)

    assert err_info.value.translation_domain == DOMAIN
    assert err_info.value.translation_key == expected_key


@pytest.mark.parametrize(
    "exc",
    [
        getattr(
            config_entry_oauth2_flow,
            "ImplementationUnavailableError",
            ValueError,
        )("credentials unavailable"),
        ValueError("Implementation not available"),
    ],
)
async def test_setup_implementation_unavailable(exc: Exception) -> None:
    """Missing application credentials raise ConfigEntryNotReady (retry), not a traceback."""
    hass = _make_hass()
    entry = _FakeEntry()
    hass.config_entries.add(entry)

    with (
        patch(
            "custom_components.kakao_noti.config_entry_oauth2_flow.async_get_config_entry_implementation",
            AsyncMock(side_effect=exc),
        ),
        pytest.raises(ConfigEntryNotReady) as err_info,
    ):
        await async_setup_entry(hass, entry)

    assert err_info.value.translation_domain == DOMAIN
    assert err_info.value.translation_key == "oauth2_implementation_unavailable"


# ---------------------------------------------------------------------------
# 2. Reauth flow (reauth -> reauth_confirm -> update existing or wrong_account)
# ---------------------------------------------------------------------------


async def test_reauth_flow_updates_existing_entry() -> None:
    """Reauthenticating with the same Kakao account updates & reloads existing entry."""
    hass = _make_hass()
    entry = _FakeEntry(
        entry_id="entry_b",
        user_id="1001",
        nickname="Alice",
        service_name="kakao_noti_2",
        access_token="old_token",
    )
    hass.config_entries.add(entry)

    flow = KakaoOAuth2FlowHandler()
    flow.hass = hass
    flow.context = {"source": SOURCE_REAUTH, "entry_id": entry.entry_id}

    # Step 1: async_step_reauth shows reauth_confirm form
    res1 = await flow.async_step_reauth(entry.data)
    assert res1["type"] is FlowResultType.FORM
    assert res1["step_id"] == "reauth_confirm"

    # Step 2: submitting reauth_confirm forwards to async_step_user()
    with patch.object(
        flow,
        "async_step_user",
        AsyncMock(return_value={"type": FlowResultType.EXTERNAL_STEP}),
    ) as mock_step_user:
        res2 = await flow.async_step_reauth_confirm({})
    assert res2["type"] is FlowResultType.EXTERNAL_STEP
    mock_step_user.assert_awaited_once_with()

    # Step 3: completing OAuth updates existing entry and preserves service_name
    with patch(
        "custom_components.kakao_noti.config_flow.fetch_kakao_user_info",
        AsyncMock(
            return_value={
                "id": 1001,
                "kakao_account": {"profile": {"nickname": "Alice Updated"}},
            }
        ),
    ):
        res3 = await flow.async_oauth_create_entry(
            {
                "auth_implementation": DOMAIN,
                "token": {
                    "access_token": "new_token_xyz",
                    "refresh_token": "new_refresh_xyz",
                    "expires_in": 21599,
                    "expires_at": 9999999999.0,
                },
            }
        )

    assert res3["type"] is FlowResultType.ABORT
    assert res3["reason"] == "reauth_successful"
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1
    assert entry.data["token"]["access_token"] == "new_token_xyz"
    assert entry.data[CONF_SERVICE_NAME] == "kakao_noti_2"
    assert entry.data[CONF_NICKNAME] == "Alice Updated"
    hass.config_entries.async_schedule_reload.assert_called_once_with(entry.entry_id)


async def test_reauth_flow_rejects_wrong_account() -> None:
    """Reauthenticating with a different Kakao user id aborts with wrong_account."""
    hass = _make_hass()
    entry = _FakeEntry(
        entry_id="entry_a",
        user_id="1001",
        nickname="Alice",
        service_name="kakao_noti",
        access_token="old_token",
    )
    hass.config_entries.add(entry)

    flow = KakaoOAuth2FlowHandler()
    flow.hass = hass
    flow.context = {"source": SOURCE_REAUTH, "entry_id": entry.entry_id}
    await flow.async_step_reauth(entry.data)

    with patch(
        "custom_components.kakao_noti.config_flow.fetch_kakao_user_info",
        AsyncMock(return_value={"id": 9999, "properties": {"nickname": "Bob"}}),
    ):
        res = await flow.async_oauth_create_entry(
            {
                "auth_implementation": DOMAIN,
                "token": {"access_token": "other_user_token"},
            }
        )

    assert res["type"] is FlowResultType.ABORT
    assert res["reason"] == "wrong_account"
    assert entry.data["token"]["access_token"] == "old_token"
    hass.config_entries.async_schedule_reload.assert_not_called()


# ---------------------------------------------------------------------------
# 3. KakaoAPI.send_memo raises translated HomeAssistantError on all failures
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("body", ['{"result_code":0}', '{"result_code": 0}'])
async def test_send_memo_success(body: str) -> None:
    """HTTP 200 with result_code 0 succeeds cleanly (with or without whitespace)."""
    hass = _make_hass()
    entry = _FakeEntry()
    session = MagicMock()
    session.async_ensure_token_valid = AsyncMock()
    session.token = {"access_token": "valid_token"}

    fake_http = MagicMock()
    fake_http.post = MagicMock(return_value=_FakeResponse(200, body))

    api = KakaoAPI(hass, entry, session)
    with patch(
        "custom_components.kakao_noti.api.async_get_clientsession",
        return_value=fake_http,
    ):
        await api.send_memo("Hello")


@pytest.mark.parametrize(
    ("token_exc", "expected_key", "starts_reauth"),
    [
        (_client_response_error(401), "auth_failed", True),
        (_client_response_error(400), "auth_failed", True),
        (_client_response_error(502), "token_refresh_failed", False),
        (TimeoutError(), "send_timeout", False),
        (aiohttp.ClientConnectionError("offline"), "cannot_connect", False),
    ],
)
async def test_send_memo_token_validation_failures(
    token_exc: Exception,
    expected_key: str,
    starts_reauth: bool,
) -> None:
    """Token refresh errors inside send_memo raise translated HomeAssistantError."""
    hass = _make_hass()
    entry = _FakeEntry()
    session = MagicMock()
    session.async_ensure_token_valid = AsyncMock(side_effect=token_exc)
    session.token = {"access_token": "tok"}

    api = KakaoAPI(hass, entry, session)
    with pytest.raises(HomeAssistantError) as err_info:
        await api.send_memo("Hello")

    assert err_info.value.translation_domain == DOMAIN
    assert err_info.value.translation_key == expected_key
    assert entry.async_start_reauth.called is starts_reauth


@pytest.mark.parametrize(
    ("post_side_effect", "response", "expected_key", "starts_reauth"),
    [
        (TimeoutError(), None, "send_timeout", False),
        (aiohttp.ClientConnectionError("net down"), None, "cannot_connect", False),
        (None, _FakeResponse(401, '{"msg":"unauthorized"}'), "auth_failed", True),
        (None, _FakeResponse(400, '{"code":-2}'), "send_failed", False),
        (None, _FakeResponse(500, "Internal Server Error"), "send_failed", False),
        (None, _FakeResponse(200, '{"result_code": -1}'), "send_failed", False),
        (None, _FakeResponse(200, "not-json"), "send_failed", False),
    ],
)
async def test_send_memo_http_and_network_failures(
    post_side_effect: Exception | None,
    response: _FakeResponse | None,
    expected_key: str,
    starts_reauth: bool,
) -> None:
    """Non-200, non-zero result_code, timeout, and network errors raise HomeAssistantError."""
    hass = _make_hass()
    entry = _FakeEntry()
    session = MagicMock()
    session.async_ensure_token_valid = AsyncMock()
    session.token = {"access_token": "tok"}

    fake_http = MagicMock()
    if post_side_effect is not None:
        fake_http.post = MagicMock(side_effect=post_side_effect)
    else:
        fake_http.post = MagicMock(return_value=response)

    api = KakaoAPI(hass, entry, session)
    entity = KakaoNotifyEntity(entry, api)

    with (
        patch(
            "custom_components.kakao_noti.api.async_get_clientsession",
            return_value=fake_http,
        ),
        pytest.raises(HomeAssistantError) as err_info,
    ):
        await entity.async_send_message("Hello", title="Alert")

    assert err_info.value.translation_domain == DOMAIN
    assert err_info.value.translation_key == expected_key
    assert entry.async_start_reauth.called is starts_reauth


# ---------------------------------------------------------------------------
# 4. Multi-account service name allocation & isolation
# ---------------------------------------------------------------------------


async def test_service_name_picks_first_unused_and_isolates_accounts() -> None:
    """Removing A (kakao_noti) while B (kakao_noti_2) exists gives C kakao_noti, not kakao_noti_2."""
    hass = _make_hass()
    assert pick_unused_service_name(hass) == "kakao_noti"

    entry_a = _FakeEntry(
        entry_id="entry_a", user_id="1", nickname="A", service_name="kakao_noti"
    )
    hass.config_entries.add(entry_a)
    assert pick_unused_service_name(hass) == "kakao_noti_2"

    entry_b = _FakeEntry(
        entry_id="entry_b", user_id="2", nickname="B", service_name="kakao_noti_2"
    )
    hass.config_entries.add(entry_b)
    assert pick_unused_service_name(hass) == "kakao_noti_3"

    # Remove Account A -> Account B (kakao_noti_2) remains; next account C MUST get kakao_noti
    hass.config_entries.remove(entry_a.entry_id)
    assert pick_unused_service_name(hass) == "kakao_noti"

    # Verify full config flow creation for Account C assigns kakao_noti
    flow = KakaoOAuth2FlowHandler()
    flow.hass = hass
    flow.context = {"source": SOURCE_USER}
    with patch(
        "custom_components.kakao_noti.config_flow.fetch_kakao_user_info",
        AsyncMock(return_value={"id": 3, "properties": {"nickname": "C"}}),
    ):
        result = await flow.async_oauth_create_entry(
            {"auth_implementation": DOMAIN, "token": {"access_token": "tok_c"}}
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_SERVICE_NAME] == "kakao_noti"

    # Set up both B and C and ensure messages route to the right account and unloading C keeps B intact
    entry_c = _FakeEntry(
        entry_id="entry_c", user_id="3", nickname="C", service_name="kakao_noti"
    )
    hass.config_entries.add(entry_c)

    sent_by_entry: list[tuple[str, str]] = []

    async def _fake_send(self: KakaoAPI, text: str) -> None:
        sent_by_entry.append((self._entry.entry_id, text))  # noqa: SLF001

    mock_session = MagicMock()
    mock_session.async_ensure_token_valid = AsyncMock()
    mock_session.token = {"access_token": "tok"}

    with (
        patch(
            "custom_components.kakao_noti.config_entry_oauth2_flow.async_get_config_entry_implementation",
            AsyncMock(return_value=MagicMock()),
        ),
        patch(
            "custom_components.kakao_noti.config_entry_oauth2_flow.OAuth2Session",
            return_value=mock_session,
        ),
        patch("custom_components.kakao_noti.async_set_service_schema"),
        patch.object(KakaoAPI, "send_memo", _fake_send),
    ):
        assert await async_setup_entry(hass, entry_b)
        assert await async_setup_entry(hass, entry_c)

        assert hass.services.has_service("notify", "kakao_noti_2")
        assert hass.services.has_service("notify", "kakao_noti")

        await hass.services.invoke("notify", "kakao_noti_2", {"message": "for B"})
        await hass.services.invoke("notify", "kakao_noti", {"message": "for C"})

    assert sent_by_entry == [("entry_b", "for B"), ("entry_c", "for C")]

    # Unload C -> notify.kakao_noti removed, notify.kakao_noti_2 still registered!
    entry_c.run_unload_callbacks()
    assert await async_unload_entry(hass, entry_c)
    assert not hass.services.has_service("notify", "kakao_noti")
    assert hass.services.has_service("notify", "kakao_noti_2")


async def test_fetch_kakao_user_info_rejects_bad_payload() -> None:
    """fetch_kakao_user_info raises RuntimeError on non-200 or missing id."""
    hass = _make_hass()
    fake_http = MagicMock()
    fake_http.get = MagicMock(return_value=_FakeResponse(401, '{"code": -401}'))
    with (
        patch(
            "custom_components.kakao_noti.api.async_get_clientsession",
            return_value=fake_http,
        ),
        pytest.raises(RuntimeError),
    ):
        await fetch_kakao_user_info(hass, "bad_tok")


# ---------------------------------------------------------------------------
# 5. Translation & placeholder consistency
# ---------------------------------------------------------------------------


def _collect_placeholders(obj: object, prefix: str = "") -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(_collect_placeholders(v, f"{prefix}.{k}" if prefix else k))
    elif isinstance(obj, str):
        out[prefix] = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", obj))
    return out


def test_translations_and_placeholders_match() -> None:
    """Ensure strings.json, en.json, and ko.json have identical keys and placeholders."""
    strings = json.loads((COMPONENT_DIR / "strings.json").read_text(encoding="utf-8"))
    en = json.loads(
        (COMPONENT_DIR / "translations" / "en.json").read_text(encoding="utf-8")
    )
    ko = json.loads(
        (COMPONENT_DIR / "translations" / "ko.json").read_text(encoding="utf-8")
    )

    assert strings == en
    assert _collect_placeholders(strings) == _collect_placeholders(ko)
    assert "reauth_confirm" in strings["config"]["step"]
    assert "reauth_successful" in strings["config"]["abort"]
    assert "wrong_account" in strings["config"]["abort"]
