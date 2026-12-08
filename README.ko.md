<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.de.md">Deutsch</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <strong>한국어</strong> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — OpenAI 전용

> **하나의 공급자. 로컬 작업 공간. 내 ChatGPT 계정.**

ChatGPT OAuth, 공식 OpenAI Responses API, 브라우저 UI, Python 및 Rust 도구 체인을 제공하는 Docker 기반 코딩 에이전트 하네스입니다.

[Microsoft FreeHand](https://github.com/microsoft/FreeHand)의 MIT 라이선스 독립 포크이며 OpenAI만 지원합니다. Microsoft, Copilot, Google, Anthropic 계정이 필요하지 않습니다. OpenAI API 키 인증도 선택할 수 있습니다. 공식 Codex CLI는 아닙니다.

[빠른 시작](#빠른-시작) · [제거 및 비활성화](#제거-및-비활성화) · [작업 공간](#작업-공간) · [보안](#보안) · [테스트](#테스트)

## 제거 및 비활성화

| 구성 요소 | 변경 사항 |
| --- | --- |
| Google Favicons | `www.google.com/s2/favicons` 요청과 웹 UI CSP의 Google 이미지 출처 제거. 로컬 아이콘 사용. |
| GitHub Copilot | 로그인, SDK 실행, 모델 선택 비활성화. `microsoft-copilot-sdk` 의존성 제거. |
| Gemini / Vertex AI | 공급자와 Google Cloud 인증 비활성화. `google-auth` 제거. |
| Anthropic / Claude | Anthropic Messages API 비활성화. `anthropic` SDK 제거. |
| 기타 모델 서비스 | OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry 및 각 CN 버전 비활성화. |
| 사용자 정의 API | OpenAI 호환 Chat Completions, 로컬 공급자, 게이트웨이 및 계정 라우팅 비활성화. |
| MCP / ACP | MCP 검색 및 실행, ACP 진입점 비활성화. |
| models.dev | 외부 모델 카탈로그 다운로드 및 수동 동기화 비활성화. |
| 업데이트 및 추가 요청 | 원격 CLI 업데이트, Electron 자동/수동 업데이트 확인, 자동 대화 제목 생성 비활성화. |
| 데스크톱 및 CI | Docker에서 Electron 제외. 데스크톱 릴리스, PyPI 배포, 야간 공급자 테스트, PR 알림 봇 제거. |

비활성화된 호환 코드, 기존 테스트 및 정적 메타데이터는 소스 트리에 남아 있을 수 있습니다.

## 빠른 시작

Docker Engine 또는 Compose가 포함된 Docker Desktop을 설치합니다. 병합 후 기본 `main` 브랜치를 사용하고 병합 전에는 `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git`을 사용합니다.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

로그에 출력된 전체 토큰 포함 URL을 엽니다. 토큰은 공유하지 마십시오. Web UI는 `127.0.0.1:8765`, OAuth 콜백은 `127.0.0.1:1455`를 사용합니다. ChatGPT를 선택하고 브라우저 인증과 구독 사용 허가를 완료한 다음 사용 가능한 모델을 선택합니다.

## 작업 공간

Python 3.15.2, Rust 1.100.1, Cargo, Git, GCC/G++, Make, pkg-config, OpenSSL 개발 헤더를 포함합니다. 인증, 기록 및 캐시는 Docker 볼륨 `freehand-home`에 저장되고 프로젝트는 `/work`에 마운트됩니다. 의존성 다운로드에는 네트워크가 필요합니다.

기존 프로젝트는 절대 경로를 `FREEHAND_WORKSPACE`에 설정합니다. Linux에서 필요한 경우 빌드 전에 `FREEHAND_UID=$(id -u)`, `FREEHAND_GID=$(id -g)`를 설정합니다. root는 사용하지 마십시오.

실제 `.git` 디렉터리가 있는 일반 저장소에서는 Git 메타데이터를 읽기 전용으로 마운트할 수 있습니다.

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

이 모드는 기록, 상태, diff 조회를 지원하지만 Git 메타데이터 쓰기와 linked worktree는 지원하지 않습니다. 기본 구성에서는 Git 메타데이터도 쓰기 가능합니다. 종료는 `docker compose down`이며 재시작 시 같은 Compose 파일을 사용합니다. 데이터 삭제가 목적이 아니라면 `-v` 옵션을 사용하지 마십시오.

## 보안

- 모델 및 인증 요청은 공식 `api.openai.com`과 `auth.openai.com`으로 제한하고 HTTP 리디렉션을 거부합니다. 브라우저 OAuth는 다른 OpenAI 로그인 리소스를 사용할 수 있으며 필수 설치 식별자는 유지합니다.
- 시스템 컨텍스트를 줄이고 환경 변수를 필터링합니다. 현재 대화, 도구 결과 및 읽은 파일은 OpenAI로 전송되며 Responses는 `store: false`를 사용합니다.
- 비root 사용자, 읽기 전용 루트 파일시스템, capabilities 제거, 권한 상승 금지, 호스트 loopback 전용 포트 게시.
- 지정 프로젝트와 선택적 읽기 전용 `.git`만 바인드 마운트합니다. 호스트 홈, SSH agent, Git 설정, Docker socket 및 호스트 PID/네트워크 네임스페이스는 공유하지 않습니다.
- **완전한 샌드박스는 아닙니다.** Bash와 터미널은 컨테이너 내 OAuth 자격 증명과 네트워크에 접근할 수 있습니다. 앱 요청 제한은 아웃바운드 방화벽이 아닙니다. 프로젝트 내부 비밀도 읽을 수 있습니다. 동적 HTML 미리보기 포트는 기본적으로 게시하지 않습니다.

## 테스트

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI는 `main`, `openai-only` push, `main` 대상 PR 및 수동 실행 시 구문, 회귀 테스트, Docker 빌드, 개발 도구를 확인합니다. 새로운 FreeHand home을 권장하며 기존 공급자 설정은 자동 마이그레이션되지 않습니다.

[MIT 라이선스](LICENSE) · [제3자 고지](THIRD_PARTY_NOTICES.md) · [전체 영어 문서](README.md)
