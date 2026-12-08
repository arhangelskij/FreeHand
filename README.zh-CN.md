<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.de.md">Deutsch</a> · <strong>简体中文</strong> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — 仅支持 OpenAI

> **单一模型服务。本地工作区。使用自己的 ChatGPT 账号。**

面向本地 Docker 开发的独立编码智能体运行框架，支持 ChatGPT OAuth、官方 OpenAI Responses API、浏览器界面以及内置 Python 和 Rust 工具链。

本项目基于 [Microsoft FreeHand](https://github.com/microsoft/FreeHand)，采用 MIT 许可证，仅支持 OpenAI。不需要 Microsoft、Copilot、Google 或 Anthropic 账号。也可以明确选择 OpenAI API 密钥认证。本项目并非官方 Codex CLI。

[快速开始](#快速开始) · [移除与禁用](#移除与禁用) · [工作区](#工作区) · [安全边界](#安全边界) · [测试](#测试)

## 移除与禁用

| 组件 | 变更 |
| --- | --- |
| Google Favicons | 移除对 `www.google.com/s2/favicons` 的请求及 Web UI CSP 中的 Google 图片来源，改用本地图标。 |
| GitHub Copilot | 禁用登录、SDK 执行和模型选择；删除 `microsoft-copilot-sdk` 依赖。 |
| Gemini / Vertex AI | 禁用模型服务及 Google Cloud 登录；删除 `google-auth` 依赖。 |
| Anthropic / Claude | 禁用 Anthropic Messages API，删除 `anthropic` SDK。 |
| 其他模型服务 | 禁用 OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry，包括各 CN 区域版本。 |
| 自定义服务 | 禁用 OpenAI 兼容 Chat Completions、本地服务、网关及账号路由。 |
| MCP / ACP | 禁用 MCP 服务发现与执行以及 ACP 入口。 |
| models.dev | 禁用外部模型目录下载，包括手动同步。 |
| 更新与额外请求 | 禁用远程 CLI 更新、Electron 自动和手动更新检查、自动生成会话标题。 |
| 桌面与 CI | Docker 不包含 Electron；移除桌面发布、PyPI 发布、多服务夜间检查及 PR 提醒机器人。 |

部分已禁用的兼容代码、旧测试和静态元数据仍可能保留；并非所有第三方引用都已物理删除。

## 快速开始

安装 Docker Engine 或带 Compose 的 Docker Desktop。合并后使用默认 `main` 分支；合并前使用 `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git`。

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

打开日志中包含令牌的完整本地 URL，不要公开令牌。Web UI 使用 `127.0.0.1:8765`，OAuth 回调使用 `127.0.0.1:1455`。选择 ChatGPT，完成浏览器授权并允许使用订阅额度，然后选择可用模型。授权成功后无需 API 密钥。

## 工作区

Python 3.15.2、Rust 1.100.1、Cargo、Git、GCC/G++、Make、pkg-config 和 OpenSSL 开发头文件均已包含。会话、认证和缓存存储在 `freehand-home` Docker 卷；项目挂载至 `/work`。依赖下载需要网络。

通过 `FREEHAND_WORKSPACE` 指定已有项目的绝对路径。Linux 用户的 UID/GID 非 1000 时，在构建前设置 `FREEHAND_UID=$(id -u)` 和 `FREEHAND_GID=$(id -g)`，不要使用 root。

普通 Git 仓库可额外将真实的 `.git` 目录以只读方式挂载：

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

此模式支持读取历史、状态和差异，不支持写入 Git 元数据，也不适用于 linked worktree；默认配置中的 Git 元数据可写。停止时使用 `docker compose down`；重启时使用原 Compose 文件。不要使用 `-v`，除非确实要删除历史和认证。

## 安全边界

- 模型及认证请求限定为官方 `api.openai.com` 和 `auth.openai.com`，拒绝 HTTP 重定向。浏览器 OAuth 可能使用其他 OpenAI 登录资源，保留必要的安装标识。
- 系统上下文已精简，环境变量经过过滤。当前对话、工具结果及所读取的文件会发送给 OpenAI；Responses 使用 `store: false`。
- 容器以非 root 用户运行，根文件系统只读，移除 capabilities，禁止提权，端口仅发布到宿主机 loopback。
- 只挂载指定项目及可选的只读 `.git`。不挂载宿主机 home、SSH agent、Git 配置或 Docker socket，不共享宿主机 PID/网络命名空间。
- **并非完整沙箱。** Bash 和终端仍能读取容器内 OAuth 凭据并访问网络；应用层限制不等于出站防火墙。项目中的秘密仍可被读取。默认不发布动态 HTML 预览端口。

## 测试

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI 在 `main`、`openai-only` 的 push、面向 `main` 的 PR 及手动触发时运行，检查语法、回归测试、Docker 构建和开发工具。建议使用新的 FreeHand home；旧服务配置不会自动迁移。

[MIT 许可证](LICENSE) · [第三方声明](THIRD_PARTY_NOTICES.md) · [完整英文文档](README.md)
