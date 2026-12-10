<p align="center">
  <img src="https://raw.githubusercontent.com/redchupa/kakao-noti/main/images/logo-v2.png" alt="Kakao Notify Logo" width="640">
</p>

<p align="center">
  <a href="https://github.com/redchupa/kakao-noti/releases/latest"><img src="https://img.shields.io/github/v/release/redchupa/kakao-noti?include_prereleases&label=release&color=brightgreen" alt="Release"></a>
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2024.4%2B-blue?logo=home-assistant&logoColor=white" alt="HA Version">
  <img src="https://img.shields.io/badge/KakaoTalk-나에게_보내기-FEE500?logo=kakaotalk&logoColor=black" alt="KakaoTalk">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/redchupa/kakao-noti?color=lightgrey" alt="License"></a>
  <img src="https://img.shields.io/badge/lang-한국어-red.svg" alt="Korean">
</p>

<p align="center">
  <a href="https://github.com/redchupa/kakao-noti/stargazers"><img src="https://img.shields.io/github/stars/redchupa/kakao-noti?style=for-the-badge&logo=github&color=yellow" alt="Stars"></a>
  <a href="https://github.com/redchupa/kakao-noti/network/members"><img src="https://img.shields.io/github/forks/redchupa/kakao-noti?style=for-the-badge&logo=github&color=blue" alt="Forks"></a>
  <a href="https://github.com/redchupa/kakao-noti/issues"><img src="https://img.shields.io/github/issues/redchupa/kakao-noti?style=for-the-badge&logo=github&color=orange" alt="Issues"></a>
  <a href="https://github.com/redchupa/kakao-noti/commits/main"><img src="https://img.shields.io/github/last-commit/redchupa/kakao-noti?style=for-the-badge&logo=github&color=brightgreen" alt="Last commit"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/github/repo-size/redchupa/kakao-noti?color=informational&label=repo%20size" alt="Repo size">
  <img src="https://img.shields.io/github/languages/top/redchupa/kakao-noti?color=blueviolet" alt="Top language">
  <img src="https://img.shields.io/maintenance/yes/2026?color=success" alt="Maintained">
  <img src="https://img.shields.io/badge/Made%20with-Python-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Made%20for-Home%20Assistant-41BDF5?logo=home-assistant&logoColor=white" alt="Made for HA">
</p>

<p align="center">
  <b>🌐 Language:</b>
  <b>🇰🇷 한국어</b> ·
  <a href="README.en.md">🇬🇧 English</a>
</p>

# 카카오톡 나에게 보내기 — Home Assistant 알림

Home Assistant에서 자동화·스크립트가 작동하면 **내 카카오톡 "나와의 채팅"** 으로 메시지가 도착하게 만드는 통합입니다.
텔레그램 봇 알림을 카톡으로 받는 셈이에요.

```yaml
# 자동화나 스크립트에서 이 한 줄만 추가하면 카톡으로 도착해요
service: notify.kakao_noti
data:
  message: "현관문이 열렸어요"
```

> 💬 이 통합은 **본인 카카오톡 "나와의 채팅"** 으로만 메시지를 보냅니다.
> 친구·가족 카톡으로 보내는 게 아니라 **내가 나에게** 보내는 형태입니다.
> ("나와의 채팅"은 카카오톡 채팅 목록 맨 위에 있는 본인 프로필 채팅방이에요.)

---

## 📑 목차

- [이 가이드를 따라가면 무엇이 됩니까](#-이-가이드를-따라가면-무엇이-됩니까)
- [어떻게 동작하나요? (3분 만에 큰 그림)](#-어떻게-동작하나요-3분-만에-큰-그림)
- [시작 전 알아둘 것 (꼭 읽어주세요)](#-시작-전-알아둘-것-꼭-읽어주세요)
- [1단계 · 카카오 디벨로퍼스에서 앱 만들기](#1단계--카카오-디벨로퍼스에서-앱-만들기)
- [2단계 · HACS로 컴포넌트 설치](#2단계--hacs로-컴포넌트-설치)
- [3단계 · HA에서 카카오 연결](#3단계--ha에서-카카오-연결)
- [4단계 · 첫 메시지 보내기](#4단계--첫-메시지-보내기)
- [실전 사용 예시](#실전-사용-예시)
- [가족·여러 명에게 보내기 (멀티 계정)](#가족여러-명에게-보내기-멀티-계정)
- [토큰은 자동으로 갱신돼요](#토큰은-자동으로-갱신돼요)
- [🔐 보안·개인정보 — 안심하고 쓰셔도 됩니다](#-보안개인정보--안심하고-쓰셔도-됩니다)
- [잘 안 될 때](#잘-안-될-때)
- [자주 묻는 질문](#자주-묻는-질문)
- [후원](#후원)
- [⭐ 별 한 번 부탁드려요](#-별-한-번-부탁드려요--다른-분들도-사용할-수-있도록)
- [라이선스](#라이선스)

---

## 🔍 어떻게 동작하나요? (3분 만에 큰 그림)

```
[HA에서 자동화 발생]
        ↓
[notify.kakao_noti 호출]
        ↓
[HA가 카카오 OAuth 토큰으로 메시지 전송]
        ↓
[카카오 서버]
        ↓
[본인 카카오톡 "나와의 채팅"에 도착] ✉️
```

설치할 때 한 번:
1. **카카오 디벨로퍼스**에 앱 만들기 (REST API 키 + Client Secret 발급) — 약 10분
2. HA에 **HACS로 이 통합 설치** — 약 5분
3. HA에서 카카오 로그인 동의 → 토큰 발급 → 자동 저장 — 약 5분
4. **테스트 발송** → 본인 카톡 도착 확인

그 후로는: 자동화에서 `notify.kakao_noti` 한 줄 호출하면 끝. 토큰 갱신은 HA가 알아서.

---

## ✨ 이 가이드를 따라가면 무엇이 됩니까

- **자동화 / 스크립트에서** `notify.kakao_noti` 한 줄로 카톡 발송
- **여러 줄·이모지·제목 지원**, 1850자 넘으면 자동 절단
- **카카오 로그인 토큰 자동 갱신** (HA가 다 알아서 해줌)
- **별도 서버·애드온 불필요** — HA 내부에서 카카오와 직접 통신
- **여러 가족 구성원** 각자 자기 카톡으로 받을 수 있게 멀티 계정 지원

> ⏱️ 끝까지 따라하는 데 **30~40분** 정도. 카카오 콘솔 설정이 처음이면 좀 더 걸릴 수 있어요.

---

## 🧭 시작 전 알아둘 것 (꼭 읽어주세요)

| 필요한 것 | 설명 |
|---|---|
| **Home Assistant** | 이 통합이 동작할 곳. 아직 없으시면 → ▶ **[Home Assistant 입문 가이드 (한국어 블로그)](https://redchupa.com/entry/%ed%99%88%ec%96%b4%ec%8b%9c%ec%8a%a4%ed%84%b4%ed%8a%b8ha-%ec%9e%85%eb%ac%b8-%ea%b0%80%ec%9d%b4%eb%93%9c/)** ← 설치부터 첫 자동화까지 단계별 한국어 안내<br/>영문/공식: [HA 공식 설치 가이드](https://www.home-assistant.io/installation/)<br/>**버전 확인**: HA 좌측 사이드바(모바일은 좌상단 햄버거 ☰) → **설정** (Settings) → **정보** (About) → **2024.4 이상** 필요 |
| **HACS** | 커뮤니티 통합을 쉽게 설치할 수 있게 해주는 "앱스토어" 같은 도구. 공식 설치 가이드: <https://www.hacs.xyz/docs/use/download/download/> |
| **외부 HTTPS 주소** ⚠️ | 카카오가 로그인 결과를 HA로 보낼 때 필요. 아래에 자세히 설명 |
| **본인 카카오 계정** | 메시지 받을 카카오톡 계정. 카카오 디벨로퍼스도 같은 계정으로 가입 |

> 💡 **메뉴 이름이 영어**로 표시되는 분께: 본 가이드의 한국어 메뉴는 영어 UI에서 이렇게 보입니다.
> 설정 = Settings · 기기 및 서비스 = Devices & Services · 자동화 = Automations · 개발자 도구 = Developer Tools · 동작 = Actions · 시스템 = System · 재시작 = Restart

### 외부 HTTPS 주소가 왜 필요한가요?

카카오에서 "로그인 성공!" 결과를 다시 HA에게 알려주려면, **외부 인터넷에서 HA에 접속할 수 있는 https 주소**가 있어야 해요. 없으면 이 통합은 동작 안 합니다.

#### 본인이 외부 HTTPS 주소를 갖고 있는지 확인하는 법

1. HA 좌측 사이드바 → **설정** → **시스템** → **네트워크** 클릭
2. **"Home Assistant URL"** 섹션 보기
3. **"인터넷 (External)"** 또는 **"외부"** URL이 `https://...` 로 채워져 있고 외부에서 그 URL이 열리면 ✅ — 다음 단계로
4. 비어 있거나 `http://` 만 있거나 본인 LAN IP(`192.168.x.x`)면 ❌ — 아래 옵션 중 하나 선택

#### 외부 HTTPS 주소 만드는 옵션

| 방법 | 비용 | 난이도 | 추천 대상 |
|---|---|---|---|
| **Nabu Casa Cloud** | 월 $6.5 (≈ 9,000원) | ⭐ 매우 쉬움 | 처음 / 네트워크 어려움 |
| **DuckDNS + Let's Encrypt 애드온** | 무료 | ⭐⭐⭐ 보통 | 네트워크 좀 다뤄봤음 |
| **Cloudflare Tunnel** | 무료 | ⭐⭐⭐ 보통 | 도메인 직접 운영 |

#### Nabu Casa Cloud 가입 절차 (처음이면 가장 쉬운 옵션)

1. HA 좌측 사이드바 → **설정** → **Home Assistant Cloud** (메뉴 없으면 **통합 추가** 에서 "Home Assistant Cloud" 검색 후 추가)
2. **"Sign up"** 또는 **"가입"** 버튼 → 이메일·비밀번호 입력
3. 가입 확인 메일이 도착하면 링크 클릭해 활성화
4. HA로 돌아와 로그인 → **"Try free for 31 days"** (31일 무료 체험) 또는 결제 선택
5. **"Remote control"** 토글 ON → 즉시 `https://랜덤문자열.ui.nabu.casa` 같은 외부 주소 발급
6. 이 URL을 새 탭에 열어 본인 HA가 정상 로그인되면 OK ✅

본인 HA 외부 주소를 메모해두세요. 3-2 단계에서 한 번 입력해야 합니다.

예: `https://abc12345.ui.nabu.casa` / `https://my-home.duckdns.org`

> ⚠️ **주의**: 본인이 외부 HTTPS 주소를 만들지 않은 상태에서 1·2단계를 진행해도 카카오 OAuth 마지막 단계에서 막힙니다. 반드시 위 확인부터 끝내세요.

---

# 1단계 · 카카오 디벨로퍼스에서 앱 만들기

> 💬 카카오 디벨로퍼스가 처음이시죠? 천천히 따라오시면 됩니다.
> 시간: 약 10~15분.

## 1-1. 카카오 디벨로퍼스 가입

1. **<https://developers.kakao.com>** 접속
2. 우상단 **로그인** 버튼 → **카카오 계정으로 로그인**
   - 메시지를 받을 본인 카카오 계정 그대로
3. 첫 가입이면 이용 약관 동의 절차 진행

## 1-2. 새 애플리케이션 만들기

1. 우상단 **"내 애플리케이션"** 클릭
2. **"애플리케이션 추가하기"** 버튼
3. 입력:
   - **앱 이름**: 자유 (예: `HA 카톡 알림`)
   - **사업자명**: 본인 이름 또는 닉네임
   - **카테고리**: 적당히 선택 (예: 라이프스타일)
4. **저장**
5. 방금 만든 앱을 클릭해서 들어가세요

## 1-3. 플랫폼 키 페이지 — 한 곳에서 4가지 설정

좌측 메뉴에서 **"앱 → 플랫폼 키"** 클릭. 그러면 **"REST API 키 수정"** 페이지가 열립니다 (또는 표에서 REST API 키 값을 클릭하면 이동).

> 📍 페이지 제목이 **"REST API 키 수정"** 인지 확인. 다른 페이지면 좌측 메뉴 → **앱 → 플랫폼 키** 다시 클릭.

> 🎯 **이 한 페이지에서 다음 4가지를 모두** 처리합니다:

### (1) REST API 키 메모하기

페이지 맨 위에 보이는 **REST API 키** (32자리 영문+숫자)
👉 클릭해서 복사 → 메모장에 보관 📌 **나중에 HA에 입력할 첫 번째 값**

### (2) 카카오 로그인 리다이렉트 URI 등록

페이지 중간에 있는 **"카카오 로그인 리다이렉트 URI"** 칸에 **정확히** 다음을 입력:

```
https://my.home-assistant.io/redirect/oauth
```

> 📌 **이 주소를 변형하지 마세요.** 한 글자라도 다르면 나중에 KOE006 에러가 발생합니다.
>
> **이게 뭐죠?** Home Assistant Foundation이 운영하는 표준 OAuth 중계 주소예요.
> 모든 HA 사용자가 공통으로 이 주소를 씁니다. 본인 HA 주소는 카카오에 노출되지 않아요.

### (3) 클라이언트 시크릿 만들기 + 활성화

같은 페이지 아래쪽에서 **"클라이언트 시크릿 → 카카오 로그인"** 섹션을 찾으세요.

> ⚠️ **"비즈니스 인증"** 섹션은 건드리지 마세요. 다른 용도입니다.

1. 코드가 비어 있거나 `-` 라면 **"코드 생성"** 클릭
2. 발급된 32자 코드 **복사해서 메모장에 보관** 📌 **나중에 HA에 입력할 두 번째 값**
3. **"활성화" 토글을 ON** 으로 변경 ⚠️ **이거 빠뜨리면 인증 실패**

### (4) 페이지 하단 [저장] 클릭 💾

⚠️ 입력만 하고 페이지를 떠나면 적용 안 됩니다. **반드시 [저장] 버튼을 누르세요.**

## 1-4. 카카오 로그인 활성화

좌측 메뉴 **"제품 설정 → 카카오 로그인"** 클릭.

- 상단 **"사용 설정"** 토글이 **ON** 인지 확인. (OFF면 ON으로)

## 1-5. talk_message (메시지 전송) 권한 허용

좌측 메뉴 **"제품 설정 → 카카오 로그인 → 동의항목"** 클릭.

스크롤 내려서 **"접근권한"** 표에서 **"카카오톡 메시지 전송 (talk_message)"** 행을 찾으세요.

1. 행의 **"설정"** 버튼 클릭
2. **동의 단계** → **"선택 동의"** 선택
3. **동의 목적**: "카카오톡 메시지 전송" (또는 자유롭게)
4. **저장**

> ⚠️ talk_message 행이 **회색**이라 클릭이 안 되면:
> 좌측 **"앱 → 멤버"** 메뉴에서 본인 카카오 계정을 **팀원으로 추가**하세요.
> 본인에게만 보내는 용도라면 그것만으로 충분합니다.

## ✅ 1단계 완료 체크

| 항목 | OK? |
|---|---|
| REST API 키 메모 | ⬜ |
| 클라이언트 시크릿 코드 메모 | ⬜ |
| 클라이언트 시크릿 "활성화" ON | ⬜ |
| 리다이렉트 URI 등록 + 페이지 [저장] | ⬜ |
| 카카오 로그인 "사용 설정" ON | ⬜ |
| talk_message 동의항목 "선택 동의" 저장 | ⬜ |

전부 ✅ 면 2단계로.

---

# 2단계 · HACS로 컴포넌트 설치

> 💬 HACS는 Home Assistant에 커뮤니티 통합/카드를 설치할 수 있게 해주는 **"앱스토어"** 같은 도구예요.
> 한 번 설치해두면 이후 다른 통합도 쉽게 추가할 수 있어요.

## 2-1. HACS가 이미 설치되어 있나요?

HA 좌측 메뉴에 **HACS** 가 보이면 → 이미 설치됨, **2-2로 건너뛰세요.**

없으면 → **HACS 공식 설치 가이드**: <https://www.hacs.xyz/docs/use/download/download/>
(HA OS / Container / Core / Supervised 각각 절차가 달라요. 본인 HA 설치 방식에 맞춰 따라하세요.
설치 중 GitHub 계정 인증 단계가 있는데, 계정 없으면 무료 가입: <https://github.com/signup>)

설치 끝나고 HA 재시작 후 좌측 메뉴에 **HACS** 가 나타나면 OK.

## 2-2. 이 통합을 HACS에 등록

> 💬 HACS는 **"공식 등록된 통합 카탈로그"** 도 있고, **"개인이 만든 통합"** 도 URL만 알면 가져올 수 있어요.
> 이 통합은 후자 ("사용자 정의 저장소") 로 가져옵니다.

아래 버튼을 누르면 내 Home Assistant의 HACS에서 이 저장소가 바로 열립니다. URL을 복사해 붙여넣을 필요가 없어요.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=redchupa&repository=kakao-noti&category=integration)

버튼이 동작하지 않으면 아래 방법으로 직접 등록하세요.

1. HA 좌측 메뉴에서 **HACS** 클릭
2. 우상단 ⋮ (점 세 개) → **"사용자 정의 저장소"** 클릭
3. 입력 창에:
   - **저장소 URL**: `https://github.com/redchupa/kakao-noti`
   - **유형**: `Integration` (통합) 선택
4. **추가**
5. 닫기

## 2-3. 다운로드

1. HACS 메인 화면 → 상단 검색창에 **"Kakao"** 입력
2. **"Send to myself on KakaoTalk Notify"** 카드가 보이면 클릭
3. 우하단 **"다운로드"** 클릭
4. 버전 선택 화면이 뜨면 최신 버전 그대로 → **"다운로드"**
5. **"Home Assistant 재시작이 필요합니다"** 안내가 보이면 → **설정 → 시스템 → 재시작 → "Home Assistant 다시 시작"**
6. 재시작 후 HA 다시 접속 (1~5분 소요)

---

# 3단계 · HA에서 카카오 연결

## 3-1. Application Credentials 등록 (한 번만)

> 💬 1단계에서 메모한 REST API 키와 Client Secret을 HA에 미리 저장하는 단계입니다.

1. **설정 → 기기 및 서비스** 이동
2. 상단 탭에서 **"애플리케이션 자격 증명"** 클릭 (영어 UI라면 "Application Credentials")
   - 또는 주소창에 직접: `https://<내 HA 주소>/config/application_credentials`
3. 우하단 **"자격 증명 추가"** 버튼
4. 다음과 같이 입력:

   | 항목 | 입력값 |
   |---|---|
   | 통합 | 드롭다운에서 **`Send to myself on KakaoTalk Notify`** 선택 |
   | 이름 | 아무거나 (예: "내 카카오 앱") |
   | OAuth Client ID | 1-3 (1) 에서 메모한 **REST API 키** 붙여넣기 |
   | OAuth Client Secret | 1-3 (3) 에서 메모한 **클라이언트 시크릿 코드** 붙여넣기 |
5. **추가** 클릭 → 자격 증명 등록 완료

## 3-2. 통합 추가하고 카카오 로그인

1. **설정 → 기기 및 서비스 → 통합 추가** 버튼 (우하단 파란 버튼)
2. 검색창에 **"Kakao"** 입력 → **"Send to myself on KakaoTalk Notify"** 클릭
3. (위에서 등록한 자격 증명이 자동 선택됨) **다음**
4. 브라우저가 **카카오 로그인 페이지로 자동 이동**
5. **본인 카카오 계정으로 로그인** (자동 로그인 상태면 곧장 다음 단계)
6. 동의 화면이 뜸:
   - **"카카오톡 메시지 전송"** 항목 **체크박스 ✅** 켜기 ⚠️ 빠뜨리면 발송 안 됨
   - **"동의하고 계속하기"** 클릭
7. 이 시점에 처음 보는 화면이 한 번 뜰 거예요 — 흰 배경에 **"My Home Assistant"** 라는 제목 + 입력 칸 + Save 버튼:
   - 화면 메시지: "You are seeing this page because you have been linked to a page in your Home Assistant instance but have not configured My Home Assistant."
   - 입력 칸에 **본인 HA의 외부 주소** 입력 (예: `https://abc12345.ui.nabu.casa` 또는 `https://my-home.duckdns.org`)
   - 끝에 `/` 나 `/auth/...` 같은 거 붙이지 마세요. 그냥 베이스 주소만.
   - **Save** 클릭
8. 자동으로 본인 HA로 돌아옴 → 🎉 **"성공" 메시지 + 통합 등록 완료**

> 💡 **이 "My Home Assistant" 화면이 뭔가요?** Home Assistant Foundation이 운영하는 표준 redirector — 카카오 OAuth 결과를 본인 HA로 다시 전달해주는 안전한 중계지점입니다. 본인 HA 주소를 한 번만 등록하면 이후 브라우저가 기억해서 자동으로 처리해요.

---

# 4단계 · 첫 메시지 보내기

테스트로 카톡을 한 번 보내봅시다. **개발자 도구 → 동작** (영문은 "Actions") 탭으로 이동.

### 방법 1 · 레거시 서비스 + GUI 폼 (가장 간단)

1. **동작 (서비스)** 드롭다운에 **`notify.kakao_noti`** 입력 → 선택
2. 자동으로 폼이 나타남:
   - **Message**: `HA에서 보낸 첫 카톡 🎉`
   - **Title** (선택): `테스트`
3. 우하단 **"동작 수행"** 클릭

> 💡 **YAML 모드만 보이고 폼이 안 나오면**: 화면 좌하단의 **"Go to UI mode"** 클릭. 또는 v0.6.x 이전 버전이면 v0.7.0+ 으로 업데이트 (GUI 폼 추가됨).

### 방법 2 · NotifyEntity 표준 (멀티 계정 동시 발송 시 편함)

1. **동작 (서비스)** 에 **`notify.send_message`** 입력 → 선택
2. **대상 → 엔티티**: `notify.kakao_noti` 선택 (멀티 계정이면 `kakao_noti_2`도 같이 선택 가능)
3. **Message**: 본문
4. **Title**: (선택) 제목
5. **동작 수행**

### 방법 3 · YAML 직접 입력 (자동화·스크립트용)

```yaml
service: notify.kakao_noti
data:
  message: "HA에서 보낸 첫 카톡 🎉"
  title: "테스트"   # 선택
```

---

→ 카카오톡을 열어서 **"나와의 채팅"** 으로 가보세요. 메시지가 도착했으면 성공! 🥳

### 카톡이 안 오면? 즉시 확인 포인트

| 확인 | 답 |
|---|---|
| **개발자 도구에서 "동작 수행" 클릭했더니 빨간 에러 박스 뜸** | 메시지 본문 빠뜨림. **Message** 필드 채우고 다시 |
| **"동작 수행"은 성공인데 카톡이 안 옴** | 통합 추가 시 카카오 동의 화면에서 "메시지 전송" 체크 안 했을 가능성. 통합 삭제 후 [3-2 단계](#3-2-통합-추가하고-카카오-로그인) 다시 — 동의 화면에서 체크박스 ✅ 확인 |
| **5~10초 기다려도 안 옴** | HA → **설정 → 시스템 → 로그** 열어서 `kakao_noti` 검색 → 에러 메시지 확인 후 [잘 안 될 때](#잘-안-될-때) 섹션 참고 |
| **다른 카톡 메시지는 잘 오는데 이것만 안 옴** | 카카오 앱 자체엔 문제 없음 — 토큰 / 동의 / 카카오 콘솔 설정 중 하나가 누락. 1단계 체크리스트 다시 |

---

## 실전 사용 예시

> ⚠️ **공통 안내**: 아래 예시들은 **템플릿** 입니다. `binary_sensor.front_door`, `sensor.living_room_temperature`, `weather.kma_fold7_weather` 같은 entity ID는 **본인 HA 환경에 있는 실제 entity로 반드시 바꿔야** 동작합니다.
>
> **본인 entity ID 확인 방법**:
> 1. **개발자 도구 → 상태** (영문 Developer Tools → States) 클릭
> 2. 검색창에 원하는 종류 입력 (예: `binary_sensor.`, `sensor.temperature`, `weather.`)
> 3. 본인 환경에 있는 entity ID 복사

### 자동화 1 (템플릿): 현관문 열림 알림

**설정 → 자동화 및 장면 → 자동화 추가** → "새 자동화 만들기" (Create new automation) → 우상단 ⋮ → **"YAML 모드로 편집"** (Edit in YAML) 후 붙여넣기:

```yaml
alias: 현관문 열림 → 카톡 알림
trigger:
  - platform: state
    entity_id: binary_sensor.front_door   # ← 본인 환경의 문 센서로 변경
    to: "on"
action:
  - service: notify.kakao_noti
    data:
      message: "현관문 열렸어요 ({{ now().strftime('%H:%M') }})"
```

### 자동화 2 (템플릿): 매일 오전 9시 날씨 요약

```yaml
alias: 오전 브리핑 카톡
trigger:
  - platform: time
    at: "09:00:00"
action:
  - service: notify.kakao_noti
    data:
      title: "오전 브리핑"
      message: |
        🗓 {{ now().strftime('%Y-%m-%d') }}
        🌡 거실 {{ states('sensor.living_room_temperature') }}°C   # ← 본인 온도 센서로 변경
        ☔ 강수확률 {{ states('sensor.rain_probability') }}%      # ← 본인 강수확률 센서 또는 weather entity로 변경
```

### 자동화 3: HA 재시작 알림 (그대로 사용 가능)

```yaml
alias: HA 시작 알림 카톡
trigger:
  - platform: homeassistant
    event: start
action:
  - delay: "00:00:30"   # 다른 통합도 다 시작될 때까지 30초 여유
  - service: notify.kakao_noti
    data:
      title: "HA 알림"
      message: |
        🏠 Home Assistant 시작됨
        ⏰ {{ now().strftime('%Y-%m-%d %H:%M:%S') }}
```

### 자동화 4 (템플릿): 비 오기 시작하면 본인+가족 동시 알림

날씨 entity의 상태가 `rainy` / `pouring` 등으로 바뀌면 알림. 6시간 쿨다운으로 비 그쳤다 다시 와도 알림 폭주 방지.

```yaml
alias: 비 시작 알림 (카톡)
trigger:
  - platform: state
    entity_id: weather.kma_fold7_weather   # 본인 환경의 날씨 entity로 수정
    to:
      - rainy
      - pouring
      - lightning-rainy
      - snowy-rainy
action:
  - service: notify.send_message
    target:
      entity_id:
        - notify.kakao_noti
        - notify.kakao_noti_2
    data:
      title: "비 시작"
      message: |
        ☔ 비가 오기 시작했어요
        🌡 기온 {{ states('sensor.kma_fold7_temperature') }}°C
        💧 습도 {{ states('sensor.kma_fold7_humidity') }}%
        🌬 풍속 {{ states('sensor.kma_fold7_wind_speed') }} m/s
        ⏰ {{ now().strftime('%H:%M') }}
  - delay: "06:00:00"   # 같은 자동화 6시간 동안 재발화 차단
mode: single
```

### 자동화 5 (패턴): 풍부한 일일 브리핑 — 1850자 한도 우회 (2건 분할)

카카오 메모는 1850자에서 자동 절단되니, 정보가 많으면 두 메시지로 분할 발송. 각 메시지가 별도 카톡으로 도착.

```yaml
alias: 오전 브리핑 (카톡)
trigger:
  - platform: time
    at: "09:00:00"
action:
  - service: notify.send_message
    target:
      entity_id: [notify.kakao_noti, notify.kakao_noti_2]
    data:
      title: "오전 브리핑 (1/2)"
      message: |
        🌤 {{ now().strftime('%m/%d') }}
        📍 {{ states('sensor.kma_fold7_location') }}

        지금 날씨: {{ states('sensor.kma_fold7_condition') }}
        기온: {{ states('sensor.kma_fold7_temperature') }}°C
        … (오늘 + 공기질 등 ~1700자)
  - delay: "00:00:01"
  - service: notify.send_message
    target:
      entity_id: [notify.kakao_noti, notify.kakao_noti_2]
    data:
      title: "오전 브리핑 (2/2)"
      message: |
        ▶ 내일·해·달·은하수
        … (내일 예보 + 일출/일몰 + 달 위상 + 은하수 관측 ~700자)
mode: single
```

---

## 가족·여러 명에게 보내기 (멀티 계정)

> 💬 아빠·엄마 카카오톡으로 각자 따로 알림을 받고 싶다면 — 각자 자기 카카오 계정으로 등록을 추가하면 됩니다.

**본인이 만든 카카오 앱에 가족을 팀원으로 추가** 하는 방식으로 진행합니다 (Application Credentials는 그대로 사용 — 새로 만들 필요 없음).

| 항목 | 설명 |
|---|---|
| 카카오 앱 | 본인이 만든 앱 그대로 |
| 가족이 해야 할 일 | 카카오 디벨로퍼스 1회 가입 + 초대 수락 |
| HA에서 추가 작업 | 시크릿(InPrivate) 브라우저로 통합 추가 시 가족 카카오 로그인 |

### ⚠️ 핵심 — **시크릿(InPrivate) 브라우저 사용 필수**

이미 본인 카카오 계정이 자동 로그인 상태인 브라우저로 두 번째 통합 추가하면, 본인 계정으로 또 등록돼서 **"카카오 알림이 이미 등록되어 있습니다"** 에러가 떠요. 가족 카카오 계정으로 로그인하려면 **시크릿/InPrivate 창을 새로 열어서** 진행해야 합니다.

| 브라우저 | 시크릿 창 단축키 |
|---|---|
| Chrome / Edge | **Ctrl + Shift + N** |
| Firefox | **Ctrl + Shift + P** |
| Safari (Mac) | **Cmd + Shift + N** |

---

### 1. 카카오 콘솔에서 가족 멤버 추가

1. 카카오 디벨로퍼스 → **본인 앱 → 좌측 "앱 → 멤버"** 메뉴
2. **"멤버 추가"** 버튼
3. 입력:
   - **카카오계정 (이메일)**: 가족이 카카오톡 가입 시 사용한 이메일 (예: `family@kakao.com`, `name@daum.net`, `name@nate.com`, `name@gmail.com`)
   - **역할**: **Viewer** ← 가장 낮은 권한으로 충분합니다 (이유: 아래 박스)
4. **저장**

> ⚠️ **가족이 카카오톡을 전화번호로만 가입했고 이메일을 등록 안 한 경우**:
> 가족이 카카오톡 앱에서 **더보기 → 설정 → 개인/보안 → 카카오 계정** 으로 가서 이메일을 먼저 등록하면 그 이메일로 멤버 추가 가능. 또는 카카오 계정 페이지(<https://accounts.kakao.com>)에서 이메일 추가.

> 💡 **왜 Viewer로 충분한가요?**
> 카카오 정책상 비즈 앱 전환 안 된 개발 단계 앱은 **앱 멤버 모두에게** talk_message 전송 가능합니다 — 권한 레벨(Owner/Editor/Message Editor/Viewer)과 무관해요. Viewer = 읽기 전용이라 가족에게 앱 설정 변경 권한이 없어 가장 안전.

### 2. 가족이 초대 수락

가족이 직접 해야 하는 절차:

1. 가족 카카오톡으로 **카카오 디벨로퍼스 초대 알림** 도착 (안 오면 4번 직접 접속)
2. 알림 클릭 → 디벨로퍼스 사이트 이동
3. **가족 본인 카카오 계정으로 로그인**
4. 알림이 안 왔으면 → 가족이 **<https://developers.kakao.com>** 직접 접속 → 우상단 로그인 → **내 애플리케이션** 클릭 → 초대받은 앱이 목록에 보이면 클릭
5. 처음 사용이면 디벨로퍼스 이용 약관 동의
6. 초대 수락 또는 자동 활성화 — 본인 앱의 **앱 → 멤버** 페이지에 가족이 **"활성"** 상태로 표시되면 ✅

> 💡 **가족 이메일을 모르겠으면**: 가족이 본인 카카오톡 앱에서 **더보기 → 설정 → 개인/보안 → 카카오 계정** 확인.

> ⚠️ **가족이 카카오 디벨로퍼스 가입에 동의해야** 이 방식이 진행됩니다. 디벨로퍼스 가입은 무료고 별도 정보 입력 거의 없으니 부담은 적어요.

### 3. HA에 두 번째 통합 추가 (시크릿 모드 필수)

1. 새 **시크릿 창** 열기 (위 단축키)
2. 시크릿 창에서 `https://<내 HA 외부주소>` 접속 → HA 로그인
3. **설정 → 기기 및 서비스 → 통합 추가**
4. **"KakaoTalk"** 또는 **"Send to myself"** 검색 → 카드 클릭
5. (Application Credentials 자동 선택) → **다음**
6. **카카오 로그인 페이지에서 가족 카카오 계정으로 로그인** ← 가장 중요
   - 또는 카카오 로그인 페이지 우측의 **QR 코드** 를 가족 카카오톡 앱(더보기 → QR 코드 스캔)으로 스캔하면 더 쉬움
7. 동의 화면에서 **"카카오톡 메시지 전송"** 체크박스 ✅ → **"동의하고 계속하기"**
8. **"My Home Assistant"** 화면이 다시 뜨면 본인 HA 외부 주소 입력 → Save (시크릿이라 처음처럼)
9. HA로 복귀 → 🎉 두 번째 통합이 **`notify.kakao_noti_2`** 로 자동 등록

> 💡 시크릿 창 닫으면 그 브라우저의 가족 로그인 정보 사라집니다 — 토큰은 이미 HA에 안전하게 저장됐으니 문제 없어요.

---

### 등록된 두 번째 서비스 사용

- 첫 번째 통합 → `notify.kakao_noti`
- 두 번째 → `notify.kakao_noti_2`
- 세 번째 → `notify.kakao_noti_3` … 자동 번호

> 💡 **같은 카카오 계정으로 두 번 등록**하려고 하면 자동으로 거부됩니다 (`카카오 알림이 이미 등록되어 있습니다` 메시지) — 안전 장치.

### 자동화에서 두 명 동시 발송

가장 깔끔한 방식 (NotifyEntity 표준):
```yaml
action:
  - service: notify.send_message
    target:
      entity_id:
        - notify.kakao_noti      # 본인
        - notify.kakao_noti_2    # 가족
    data:
      title: "공지"
      message: "..."
```

또는 레거시 방식 두 번 호출:
```yaml
action:
  - service: notify.kakao_noti
    data:
      message: "..."
  - service: notify.kakao_noti_2
    data:
      message: "..."
```

---

## 토큰은 자동으로 갱신돼요

- 카카오 로그인 토큰은 **6시간**마다 자동 갱신됩니다 (HA가 알아서 처리)
- 갱신 토큰은 **2개월** 동안 유효 — 그 사이에 한 번이라도 메시지를 보내면 자동 연장
- **2개월 동안 한 번도 안 보낸 경우**에만 다시 로그인 필요 — 아래 "재인증" 참고

### 재인증 (토큰 만료 시)

1. **설정 → 기기 및 서비스**에 표시된 **재인증 필요 (재구성)** 버튼을 클릭합니다.
2. 안내 창에서 확인을 누른 뒤 기존과 **동일한 카카오 계정**으로 다시 로그인해 동의하면 통합 삭제 없이 바로 복구됩니다.

> 💡 Application Credentials는 살아있으니 다시 등록할 필요 없음. 자격증명을 새로 만들고 싶으면 **설정 → 기기 및 서비스 → "애플리케이션 자격 증명"** 탭에서 삭제 후 다시 추가.

### 통합 완전 제거

자동화·스크립트에서 `notify.kakao_noti` 호출 부분을 먼저 정리한 다음:

1. **설정 → 기기 및 서비스 → Kakao Notify** → ⋮ → **삭제**
2. (선택) **애플리케이션 자격 증명** 에서 자격 증명도 삭제
3. (선택) HACS → 통합 → "Send to myself on KakaoTalk Notify" → ⋮ → **제거** (컴포넌트 코드까지 삭제)
4. HA 재시작

---

## 🔐 보안·개인정보 — 안심하고 쓰셔도 됩니다

> 💡 한마디로: **이 통합은 본인 카톡에 메시지를 "보내기만" 합니다. 카톡 내용을 읽거나 친구 목록을 가져오거나 다른 사람과 대화한 내역을 볼 수 없습니다.**

### ✅ 이 통합이 할 수 있는 것 (단 하나)

- 본인 카카오톡의 **"나와의 채팅"** 으로 **메시지 발송** (카카오 공식 API `talk/memo/default/send`)

### 🚫 이 통합이 **할 수 없는** 것

- ❌ 본인의 다른 카톡 대화 **읽기** (친구·단톡방 메시지 불가)
- ❌ 친구 목록·연락처 **조회**
- ❌ 다른 사람에게 메시지 **발송** (오직 "나"에게만)
- ❌ 카카오톡 프로필·사진·상태 메시지 **변경**
- ❌ 카카오 결제·페이·송금 같은 금융 기능
- ❌ 카카오 메일·캘린더·기프트 등 다른 카카오 서비스 접근

→ 카카오 OAuth 동의 화면에서 **"카카오톡 메시지 전송 (talk_message)" 한 가지 권한만** 요청합니다. 다른 권한은 코드에서 요청조차 하지 않습니다.

### 🔑 본인의 인증 정보는 어디 저장되나요?

| 정보 | 저장 위치 | 외부 노출? |
|---|---|---|
| 카카오 REST API Key, Client Secret | **본인 HA의 암호화된 저장소** (`.storage/application_credentials`) | ❌ 본인 HA 안에만 |
| 카카오 access_token, refresh_token | **본인 HA의 암호화된 저장소** (`.storage/core.config_entries`) | ❌ 본인 HA 안에만 |
| 메시지 본문 | 발송 시점에만 카카오로 전송 — HA에 따로 저장 X | (카카오 서버에는 본인 카톡 기록으로 남음) |

→ **이 컴포넌트 자체나 GitHub 저장소에는 어떤 사용자 정보도 하드코딩되어 있지 않습니다.** 코드는 [GitHub](https://github.com/redchupa/kakao-noti)에서 직접 확인 가능 (소스 공개, RSAL-1.0).

### 🌐 통신 경로

```
HA (본인 집) ──HTTPS──> kapi.kakao.com (카카오 공식 서버) ──> 본인 카톡
```

- 모든 통신은 **HTTPS 암호화**
- **별도 중계 서버 / 클라우드 / Bridge 없음** — HA가 카카오 공식 API로 직접 통신
- 개발자(저)에게 본인 메시지가 전달되지 않음. 본인의 HA ↔ 카카오 서버 사이에서만 오감

### 🛑 언제든 본인이 통제 가능

| 하고 싶은 것 | 어떻게 |
|---|---|
| 발송 잠시 중단 | 자동화·스크립트에서 호출 부분 비활성화 |
| 토큰 폐기 | 통합 삭제 (설정 → 기기 및 서비스 → Kakao Notify → ⋮ → 삭제) |
| 카카오 앱 자체 폐기 | 카카오 디벨로퍼스에서 앱 삭제 — 즉시 모든 토큰 무효 |
| 동의 철회 | 카카오 계정 ([accounts.kakao.com](https://accounts.kakao.com)) → 외부 서비스 연결 관리 → 본인 앱 연결 해제 |

### 🔍 "talk_message 동의" 가 정확히 무엇을 허락하나요?

카카오 동의 화면에서 체크하시는 **"카카오톡 메시지 전송"** 의 의미:

- ✅ 이 앱이 **본인에게만** 카카오톡 메시지를 보낼 수 있음
- ❌ 본인의 카톡 대화 내역을 읽을 수 있다는 뜻이 **아님**
- ❌ 친구에게 메시지를 보낼 수 있다는 뜻이 **아님**

카카오 공식 정책상 **개발 단계 앱 (비즈 앱 전환 X)** 은 **앱 멤버 본인에게만** 메시지 전송 가능합니다. 즉 이 통합으로 다른 사람을 스팸 발송하는 것은 **카카오가 원천 차단**합니다.

### 📜 코드 검증

100% 오픈소스. 의심되는 부분이 있으면 직접 검토 가능:

- `custom_components/kakao_noti/api.py` — 카카오 API 호출 로직 (보내는 API만 호출)
- `custom_components/kakao_noti/const.py` — 사용하는 카카오 endpoint URL 3개 (authorize · token · memo send)
- `custom_components/kakao_noti/notify.py` — 메시지 발송 함수

→ <https://github.com/redchupa/kakao-noti/tree/main/custom_components/kakao_noti>

---

## 잘 안 될 때

### 통합 추가 단계

| 화면에 뜨는 메시지 | 원인 | 해결 |
|---|---|---|
| **"Application Credentials 등록 필요"** | 3-1 단계 안 함 | 3-1 다시 진행 |
| 카카오 화면에 **"KOE006 앱 관리자 설정 오류"** | 리다이렉트 URI 불일치 | 1-3 (2) 의 URI가 `https://my.home-assistant.io/redirect/oauth` 정확히 일치하는지 확인 + 페이지 하단 [저장] 눌렀는지 확인 |
| **"KOE003"** | 잘못된 REST API 키 | 3-1에 붙여넣은 Client ID 확인 (오타·다른 앱) |
| **"KOE101 앱 권한 없음"** | 카카오 로그인 활성화 OFF | 1-4 단계 확인 |
| 동의 화면에 **"메시지 전송"** 항목이 없음 | talk_message 미설정 또는 회색 | 1-5 단계 확인. 회색이면 팀원 등록 필요 |
| **"Unauthorized"** 류 | Client Secret 불일치 | 1-3 (3) "활성화" ON + 코드 정확히 복사했는지 |
| **"카카오 알림이 이미 등록되어 있습니다"** | 같은 카카오 계정으로 또 등록 시도 | 멀티 계정 등록은 **반드시 시크릿/InPrivate 창**에서 가족 계정으로 로그인. [멀티 계정 섹션](#가족여러-명에게-보내기-멀티-계정) 참고 |
| 동의 화면에 talk_message 항목이 **회색**으로 비활성 | 가족이 앱 멤버 등록 안 됨 | 1단계 카카오 콘솔 → **앱 → 멤버** → 가족 카카오 이메일 추가 (Viewer 권한 OK) → 가족이 디벨로퍼스 가입+초대 수락 |
| HACS에서 **"Send to myself..."** 카드가 검색해도 안 보임 | 사용자 정의 저장소 등록 직후 캐시 | HACS 화면 새로고침 (F5) 또는 30초~1분 기다림. 그래도 없으면 저장소 URL 오타 확인 (`https://github.com/redchupa/kakao-noti`) |
| Application Credentials의 **"통합"** 드롭다운에 항목이 없음 | HACS 다운로드 후 HA 재시작 안 함 | **설정 → 시스템 → 재시작** 한 번 더 |
| 카카오 콘솔 메뉴가 가이드와 **다르게 보임** | 카카오가 UI를 종종 개편함 | 메뉴 이름이 약간 달라도 의미가 같으면 그쪽 클릭. 못 찾으면 GitHub Issues에 화면 캡처 첨부해서 문의 |

### My Home Assistant 페이지에서

| 증상 | 해결 |
|---|---|
| **"Home Assistant URL 입력"** 화면이 뜸 | 본인 HA 외부 주소 입력 (예: `https://abc.ui.nabu.casa`). 끝에 `/` 붙이지 말 것 |
| Save 눌렀는데 **"연결 안 됨"** | 입력한 주소가 정말 외부에서 접속 가능한지 확인. 다른 네트워크(LTE)에서 그 URL로 HA가 열리는지 |

### 사용 중

| 증상 | 해결 |
|---|---|
| 통합 추가는 됐는데 카톡이 안 옴 | 카카오 로그인 동의 시 "메시지 전송" 체크를 안 함. 통합 삭제 후 3-2 다시 |
| 잘 되다가 갑자기 발송 실패 (401 류) | 2개월 미사용 등으로 토큰 만료 → **설정 → 기기 및 서비스**에서 **재인증(재구성)** 진행 |
| 긴 메시지가 잘림 | 정상 동작 — 1850자 넘으면 자동 절단되고 끝에 `\n… (이하 생략)` 붙음 |

### 자세한 로그 확인

`configuration.yaml` 에 추가 후 HA 재시작:

```yaml
logger:
  default: warning
  logs:
    custom_components.kakao_noti: debug
```

그 후 **설정 → 시스템 → 로그** 에서 `kakao_noti` 검색.

---

## 자주 묻는 질문

**Q. 친구나 가족 카톡으로도 보낼 수 있나요?**
A. 이 통합은 **"나에게 보내기" 만** 지원합니다 (카카오톡 "나와의 채팅"으로만). 친구에게 보내려면 카카오 비즈니스 채널 + 알림톡 같은 별도 유료 서비스가 필요해요. 가족 각자에게 보내는 건 **각자 자기 계정으로 따로 등록** 하면 됩니다 ([멀티 계정](#가족여러-명에게-보내기-멀티-계정) 참고).

**Q. HA 외부 주소가 없으면 절대 안 되나요?**
A. 카카오가 로그인 결과를 HA로 돌려보내는 단계가 있어서 **외부 https 주소가 필요합니다.** Nabu Casa Cloud(월 결제, 가장 쉬움), DuckDNS+Let's Encrypt(무료), Cloudflare Tunnel(무료) 중 하나로 마련하세요.

**Q. 하루에 카톡 몇 개까지 보낼 수 있나요?**
A. 카카오 "나에게 보내기"는 사용자당 **하루 100~500건** (앱 등급에 따라). 일반 자동화에는 충분합니다.

**Q. 카톡 답장으로 HA를 제어할 수 있나요?**
A. 이 통합은 **발송 전용** 입니다. 양방향이 필요하면 텔레그램 봇이 더 좋아요.

**Q. iPhone에서도 카톡으로 받을 수 있나요?**
A. 네 — 카카오톡 앱이 설치된 모든 기기에서 받을 수 있어요 (Android/iOS/PC). HA는 메시지를 카카오 서버로 보내고, 카카오가 본인 모든 기기로 푸시합니다.

**Q. HACS 없이 설치할 수 있나요?**
A. 가능합니다 (수동 복사). 이 저장소의 `custom_components/kakao_noti/` 폴더 전체를 HA의 `config/custom_components/` 안에 복사 후 HA 재시작. 하지만 HACS 쓰면 업데이트가 자동이라 권장합니다.

**Q. 업데이트는 어떻게 받나요?**
A. HACS → 통합 → "Send to myself on KakaoTalk Notify" 카드에 새 버전이 있으면 **업데이트 가능** 배지가 표시됩니다. 클릭 → 최신 버전 다운로드 → HA 재시작. 기존 통합 entry·자동화·토큰은 그대로 살아있어요.

---

## 후원

이 통합이 유용하셨다면 커피 한 잔 후원 부탁드려요! 🙏

<table>
  <tr>
    <td align="center">
      <b>Toss (토스)</b><br>
      <img src="https://raw.githubusercontent.com/redchupa/kakao-noti/main/images/toss-donation.png" width="200">
    </td>
    <td align="center">
      <b>PayPal</b><br>
      <img src="https://raw.githubusercontent.com/redchupa/kakao-noti/main/images/paypal-donation.png" width="200">
    </td>
  </tr>
</table>

---

## 지원 / 문의

- **이슈 / 버그 제보**: <https://github.com/redchupa/kakao-noti/issues>
- **사용 후기 / 질문**: <https://github.com/redchupa/kakao-noti/discussions>

---

## ⭐ 별 한 번 부탁드려요 — 다른 분들도 사용할 수 있도록

이 통합이 잘 동작했다면 GitHub 저장소에 **별(Star)** 을 눌러주세요.
별이 많을수록 GitHub 검색·HACS 카탈로그에서 위로 올라와 **다른 분들이 이 통합을 더 쉽게 발견** 할 수 있어요. 한국에서 카카오톡 알림이 필요한 누군가가 이걸 더 빨리 찾도록 도와주는 작은 행동입니다.

### 별 누르는 방법

1. <https://github.com/redchupa/kakao-noti> 접속 (HACS에 등록한 그 저장소 URL과 동일)
2. **GitHub 로그인** (계정 없으면 무료 가입: <https://github.com/signup> · HACS 사용 중이면 이미 있는 그 계정)
3. 페이지 **우상단** 의 **☆ Star** 버튼 클릭 → **★ Starred** 로 변하면 완료
4. 옆에 표시되는 별 카운트가 1 증가 ✨ — 다음 한국 사용자가 더 쉽게 찾을 거예요

---

## 라이선스

RSAL-1.0 — [LICENSE](LICENSE)

---

**문제가 생기거나 개선 아이디어 있으면 GitHub Issues로 알려주세요!**

<!-- ai-policy:start -->
## 🛡️ AI 사용 및 서버 보호 정책

이 저장소의 코드는 **Kakao** 서버에 부담을 주지 않도록 요청 간격·대기·쿨다운 같은 **서버 보호 로직**을 포함하고 있습니다.
코드를 일부만 가져가거나 AI 도구로 재작성하더라도 이 로직을 제거·우회·단축하는 것은 허용되지 않습니다.
AI 코딩 도구와 에이전트는 [AGENTS.md](AGENTS.md)의 규칙을 따라야 합니다. 재사용 조건은 [LICENSE](LICENSE)(RSAL-1.0: 비상업 사용, 서버 보호 로직 유지 의무, AI 학습 금지)를 확인하세요.
<!-- ai-policy:end -->
