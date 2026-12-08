<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <strong>Українська</strong> · <a href="README.de.md">Deutsch</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — лише OpenAI

> **Один провайдер. Локальний робочий простір. Ваш обліковий запис ChatGPT.**

Незалежний агентний фреймворк для локальної розробки в Docker із ChatGPT OAuth, офіційним OpenAI Responses API, вебінтерфейсом та вбудованими інструментами Python і Rust.

Цей форк [Microsoft FreeHand](https://github.com/microsoft/FreeHand) під ліцензією MIT призначений виключно для OpenAI. Облікові записи Microsoft, Copilot, Google чи Anthropic не потрібні. За бажанням можна використовувати API-ключ OpenAI. Це не офіційний Codex CLI.

[Швидкий старт](#швидкий-старт) · [Що вилучено](#що-вилучено-або-вимкнено) · [Робочий простір](#робочий-простір) · [Безпека](#безпека) · [Тести](#тести)

## Що вилучено або вимкнено

| Компонент | Зміна |
| --- | --- |
| Google Favicons | Вилучено запити до `www.google.com/s2/favicons` та джерела зображень Google із CSP вебінтерфейсу. Іконки локальні. |
| GitHub Copilot | Вимкнено вхід, запуск SDK і вибір моделей; вилучено залежність `microsoft-copilot-sdk`. |
| Gemini / Vertex AI | Вимкнено провайдерів та авторизацію Google Cloud; вилучено `google-auth`. |
| Anthropic / Claude | Вимкнено Anthropic Messages API; вилучено SDK `anthropic`. |
| Інші сервіси | Вимкнено OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry та відповідні регіональні варіанти. |
| Сторонні API | Вимкнено OpenAI-сумісні Chat Completions, локальні провайдери, шлюзи та маршрутизацію облікових записів. |
| MCP / ACP | Вимкнено виявлення й виконання MCP-серверів та точку входу ACP. |
| models.dev | Вимкнено завантаження зовнішнього каталогу моделей, зокрема ручну синхронізацію. |
| Оновлення й додаткові запити | Вимкнено віддалені оновлення CLI, автоматичні й ручні перевірки оновлень Electron та автоматичне створення заголовків розмов. |
| Desktop і CI | Electron не входить до Docker-образу; вилучено процеси публікації desktop і PyPI, нічні перевірки сторонніх провайдерів та бота нагадувань у PR. |

Вимкнений код сумісності, старі тести та статичні метадані можуть залишатися у вихідному коді.

## Швидкий старт

Встановіть Docker Engine або Docker Desktop із Compose. Після злиття використовуйте основну гілку `main`. До злиття клонуйте `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git`.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

Відкрийте повне локальне посилання з токеном із журналу; не поширюйте токен. Web UI працює на `127.0.0.1:8765`, OAuth callback — на `127.0.0.1:1455`. Виберіть ChatGPT, авторизуйтеся в браузері, дозвольте використання лімітів підписки та виберіть доступну модель.

## Робочий простір

До образу входять Python 3.15.2, Rust 1.100.1, Cargo, Git, GCC/G++, Make, pkg-config та заголовкові файли OpenSSL. Історія, авторизація та кеші зберігаються у Docker-томі `freehand-home`. Проєкт монтується в `/work`. Для завантаження залежностей потрібна мережа.

Вкажіть абсолютний шлях наявного проєкту через `FREEHAND_WORKSPACE`. У Linux за потреби встановіть `FREEHAND_UID=$(id -u)` та `FREEHAND_GID=$(id -g)` перед збіркою; не використовуйте root.

Для звичайного Git-репозиторію зі справжнім каталогом `.git` можна змонтувати метадані лише для читання:

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

Цей режим дозволяє читати історію, стан і diff, але не записувати метадані Git. Linked worktree не підтримується. У стандартній конфігурації метадані доступні для запису. Зупинка: `docker compose down`. Для перезапуску використовуйте ті самі файли Compose. Не додавайте `-v`, якщо не маєте наміру видалити історію та авторизацію.

## Безпека

- Запити до моделі й авторизації обмежені офіційними `api.openai.com` та `auth.openai.com`. HTTP-перенаправлення заборонені. Браузерний OAuth може використовувати інші ресурси OpenAI; необхідний ідентифікатор встановлення збережено.
- Системний контекст скорочено, змінні середовища фільтруються. Поточний контекст, результати інструментів і прочитані файли надсилаються OpenAI; Responses використовує `store: false`.
- Контейнер працює без root, з кореневою файловою системою лише для читання, без capabilities та підвищення привілеїв. Порти опубліковано лише на loopback хоста.
- Монтується лише вибраний проєкт та, опційно, його `.git` лише для читання. Домашній каталог хоста, SSH agent, конфігурація Git, Docker socket і простори імен PID/мережі хоста не підключаються.
- **Це не повноцінна пісочниця.** Bash і термінал можуть читати OAuth-дані всередині контейнера та звертатися до мережі. Обмеження застосунку не є мережевим брандмауером. Секрети в проєкті також доступні. Динамічний порт HTML-preview за замовчуванням не опубліковано.

## Тести

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI запускається для push у `main` та `openai-only`, PR у `main` та вручну. Перевіряє синтаксис, регресійні тести, збірку Docker та інструменти розробки. Рекомендовано новий FreeHand home; старі конфігурації провайдерів автоматично не мігрують.

[Ліцензія MIT](LICENSE) · [Сторонні ліцензії](THIRD_PARTY_NOTICES.md) · [Повна англійська документація](README.md)
