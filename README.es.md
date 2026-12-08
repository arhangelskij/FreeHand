<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.de.md">Deutsch</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.fr.md">Français</a> · <strong>Español</strong></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — solo OpenAI

> **Un único proveedor. Un espacio de trabajo local. Tu cuenta de ChatGPT.**

Un entorno independiente para agentes de programación en Docker, con ChatGPT OAuth, la API oficial OpenAI Responses, una interfaz web local y herramientas de Python y Rust integradas.

Este fork de [Microsoft FreeHand](https://github.com/microsoft/FreeHand) tiene licencia MIT y está dedicado exclusivamente a OpenAI. No requiere cuentas de Microsoft, Copilot, Google o Anthropic. Se conserva la opción explícita de autenticación con una clave API de OpenAI. No es el CLI oficial de Codex.

[Inicio rápido](#inicio-rápido) · [Cambios](#componentes-eliminados-o-desactivados) · [Proyecto](#espacio-de-trabajo) · [Seguridad](#seguridad) · [Pruebas](#pruebas)

## Componentes eliminados o desactivados

| Componente | Cambio |
| --- | --- |
| Google Favicons | Eliminadas las solicitudes a `www.google.com/s2/favicons` y los orígenes de imágenes de Google en la CSP; iconos locales. |
| GitHub Copilot | Desactivados inicio de sesión, ejecución del SDK y selección de modelos; eliminada la dependencia `microsoft-copilot-sdk`. |
| Gemini / Vertex AI | Desactivados proveedores y autenticación de Google Cloud; eliminado `google-auth`. |
| Anthropic / Claude | Desactivada la API Anthropic Messages; eliminado el SDK `anthropic`. |
| Otros servicios | Desactivados OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry, incluidas sus variantes CN. |
| API personalizadas | Desactivados Chat Completions compatible con OpenAI, proveedores locales, gateways y enrutamiento de cuentas. |
| MCP / ACP | Desactivados descubrimiento y ejecución de MCP y punto de entrada ACP. |
| models.dev | Desactivadas descargas del catálogo externo y sincronización manual. |
| Actualizaciones y solicitudes adicionales | Desactivadas las actualizaciones remotas del CLI, las comprobaciones automáticas y manuales de Electron y la generación automática de títulos. |
| Escritorio y CI | Electron excluido de Docker; eliminados los procesos de publicación de escritorio y PyPI, pruebas nocturnas multiproveedor y recordatorios de PR. |

El árbol de código puede conservar código de compatibilidad desactivado, pruebas antiguas y metadatos estáticos.

## Inicio rápido

Instala Docker Engine o Docker Desktop con Compose. Tras la fusión, utiliza la rama predeterminada `main`. Antes de fusionar, usa `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git`.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

Abre la URL completa con el token que aparece en los logs; no compartas el token. La interfaz web usa `127.0.0.1:8765` y el callback OAuth `127.0.0.1:1455`. Selecciona ChatGPT, autoriza desde el navegador y concede el uso del plan, luego elige un modelo disponible.

## Espacio de trabajo

Incluye Python 3.15.2, Rust 1.100.1, Cargo, Git, GCC/G++, Make, pkg-config y cabeceras de desarrollo OpenSSL. El historial, la autenticación y las cachés persisten en el volumen `freehand-home`. El proyecto se monta en `/work`. Descargar dependencias requiere acceso a la red.

Configura `FREEHAND_WORKSPACE` con la ruta absoluta del proyecto existente. En Linux, si es necesario, define `FREEHAND_UID=$(id -u)` y `FREEHAND_GID=$(id -g)` antes de construir, sin utilizar root.

En un repositorio Git normal con un directorio `.git` real puedes montar sus metadatos en modo de solo lectura:

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

Este modo permite consultar historial, estado y diferencias, pero no escribir metadatos Git. No admite linked worktrees. En la configuración estándar los metadatos son modificables. Detén el servicio con `docker compose down` y reinícialo con los mismos archivos Compose; no añadas `-v` salvo que quieras eliminar los datos.

## Seguridad

- Las solicitudes de modelos y autenticación se limitan a los dominios oficiales `api.openai.com` y `auth.openai.com`, sin redirecciones HTTP. OAuth en el navegador puede usar otros recursos de inicio de sesión de OpenAI; se conserva el identificador de instalación necesario.
- Contexto del sistema reducido y variables de entorno filtradas. El contexto activo, los resultados de herramientas y los archivos leídos se envían a OpenAI; Responses utiliza `store: false`.
- Usuario sin root, sistema de archivos raíz de solo lectura, capabilities eliminadas, escalada de privilegios prohibida y puertos publicados únicamente en el loopback del host.
- Solo se monta el proyecto elegido y opcionalmente su `.git` de solo lectura. No se comparten el home, agente SSH, configuración Git, socket Docker ni espacios de nombres PID/red del host.
- **No es un sandbox completo.** Bash y el terminal pueden acceder a las credenciales OAuth del contenedor y a la red. Las restricciones de la aplicación no son un cortafuegos de salida. Los secretos del proyecto siguen siendo accesibles. El puerto dinámico de vista previa HTML no se publica por defecto.

## Pruebas

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI se ejecuta en push a `main` y `openai-only`, PR hacia `main` y ejecuciones manuales. Comprueba sintaxis, regresiones, compilación Docker y herramientas de desarrollo. Se recomienda un FreeHand home nuevo; las configuraciones de proveedores anteriores no se migran automáticamente.

[Licencia MIT](LICENSE) · [Avisos de terceros](THIRD_PARTY_NOTICES.md) · [Documentación completa en inglés](README.md)
