<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.de.md">Deutsch</a> · <a href="README.zh-CN.md">简体中文</a> · <strong>日本語</strong> · <a href="README.ko.md">한국어</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — OpenAI 専用

> **ひとつのプロバイダー。ローカルの作業環境。自分の ChatGPT アカウント。**

ChatGPT OAuth、公式 OpenAI Responses API、ブラウザー UI、Python と Rust のツールチェーンを備えた、Docker 向けの独立したコーディングエージェント・ハーネスです。

[Microsoft FreeHand](https://github.com/microsoft/FreeHand) の MIT ライセンスのフォークで、OpenAI 専用です。Microsoft、Copilot、Google、Anthropic のアカウントは不要です。OpenAI API キーによる認証も選択できます。公式 Codex CLI ではありません。

[クイックスタート](#クイックスタート) · [削除と無効化](#削除と無効化) · [作業環境](#作業環境) · [セキュリティ](#セキュリティ) · [テスト](#テスト)

## 削除と無効化

| コンポーネント | 変更内容 |
| --- | --- |
| Google Favicons | `www.google.com/s2/favicons` へのリクエストを削除。ローカルアイコンを使用し、CSP の Google 画像ソースも削除。 |
| GitHub Copilot | ログイン、SDK 実行、モデル選択を無効化。`microsoft-copilot-sdk` を依存関係から削除。 |
| Gemini / Vertex AI | プロバイダーと Google Cloud 認証を無効化。`google-auth` を削除。 |
| Anthropic / Claude | Anthropic Messages API を無効化し、`anthropic` SDK を削除。 |
| その他のサービス | OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry および各 CN バリアントを無効化。 |
| カスタム API | OpenAI 互換 Chat Completions、ローカルプロバイダー、ゲートウェイ、アカウントルーティングを無効化。 |
| MCP / ACP | MCP の検出・実行と ACP エントリーポイントを無効化。 |
| models.dev | 外部モデルカタログの取得と手動同期を無効化。 |
| 更新・追加リクエスト | CLI のリモート更新、Electron の自動・手動更新チェック、会話タイトルの自動生成を無効化。 |
| デスクトップ・CI | Docker に Electron を含めず、デスクトップ公開、PyPI 公開、夜間マルチプロバイダーチェック、PR リマインダーを削除。 |

無効化された互換コード、旧テスト、静的メタデータがソースに残る場合があります。

## クイックスタート

Docker Engine または Compose 対応の Docker Desktop を用意してください。マージ後は `main`、マージ前は `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git` を使用します。

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

ログに表示されるトークン付きの完全な URL を開きます。トークンは共有しないでください。Web UI は `127.0.0.1:8765`、OAuth コールバックは `127.0.0.1:1455` です。ChatGPT を選び、ブラウザーで認証し、プラン使用を許可して利用可能なモデルを選択します。

## 作業環境

Python 3.15.2、Rust 1.100.1、Cargo、Git、GCC/G++、Make、pkg-config、OpenSSL 開発用ヘッダーを同梱。認証、履歴、キャッシュは Docker ボリューム `freehand-home` に保存され、プロジェクトは `/work` にマウントされます。依存関係のダウンロードにはネットワークが必要です。

既存プロジェクトの絶対パスを `FREEHAND_WORKSPACE` に設定します。Linux では必要に応じてビルド前に `FREEHAND_UID=$(id -u)` と `FREEHAND_GID=$(id -g)` を設定し、root は使用しないでください。

通常の Git リポジトリでは実体のある `.git` ディレクトリを読み取り専用にできます。

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

履歴・状態・差分は参照できますが Git メタデータへの書き込みはできません。linked worktree には非対応で、標準構成では Git メタデータも書き込み可能です。停止は `docker compose down`。再起動時は同じ Compose ファイルを使用し、データ削除を意図しない限り `-v` を付けないでください。

## セキュリティ

- モデルと認証のリクエストは公式 `api.openai.com` と `auth.openai.com` に制限し、HTTP リダイレクトを拒否します。ブラウザー OAuth は他の OpenAI ログインリソースも使用する場合があり、必要なインストール識別子は保持します。
- システムコンテキストを縮小し、環境変数をフィルタリングします。会話コンテキスト、ツール結果、読み取ったファイルは OpenAI に送信され、Responses は `store: false` を使用します。
- 非 root、読み取り専用ルートファイルシステム、capabilities 削除、権限昇格禁止、ホストの loopback のみにポートを公開します。
- 指定したプロジェクトと任意の読み取り専用 `.git` のみをマウントし、ホストのホーム、SSH agent、Git 設定、Docker socket、PID/ネットワーク名前空間は共有しません。
- **完全なサンドボックスではありません。** Bash と端末からコンテナ内の OAuth 認証情報やネットワークにアクセスできます。アプリケーションの制限は送信ファイアウォールではありません。プロジェクト内の秘密情報も参照可能です。動的 HTML プレビュー用ポートは既定では公開されません。

## テスト

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI は `main` と `openai-only` への push、`main` 宛の PR、手動実行で構文、回帰テスト、Docker ビルド、開発ツールを検証します。新規 FreeHand home を推奨します。旧プロバイダー設定は自動移行しません。

[MIT ライセンス](LICENSE) · [第三者ライセンス通知](THIRD_PARTY_NOTICES.md) · [英語の完全版](README.md)
