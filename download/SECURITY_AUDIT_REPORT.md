# SECURITY AUDIT REPORT — DROPP (Fase 1 + Fase 2)

Fecha: 2026-12-18 · Branch: `security/audit` · Ningún valor secreto aparece en este documento.

## 0. Resumen

| # | Hallazgo | Gravedad | Acción |
|---|---|---|---|
| 1 | **El editor de n8n y la API pública (`/api/v1`) son accesibles desde internet** por el túnel ngrok (`/`, `/signin`, `/rest/settings` → 200; `/api/v1/workflows` → 401 sin key). La API key de n8n se expuso en el chat, así que alguien con esa key controla n8n desde fuera | **Crítica** | Rotar la API key de n8n primero (§2.3). Fase 3: bloquear todo salvo `/webhook/*` en ngrok |
| 2 | El **client secret de Shopify** (`shpss_…`, app N8N-INTEGRATION) se expuso en el chat y está guardado en **3** credenciales de n8n | Alta | Rotar (§2.2) y actualizar las 3 credenciales |
| 3 | **Authtoken de ngrok** expuesto en el chat; en texto plano en `ngrok.yml` y en un `.bak` viejo | Alta | Rotar (§2.1) |
| 4 | La **misma API key de n8n** (label `n8n-mcp`, casi todos los scopes) la usan el MCP de Claude Code y el workflow de renovación de token | Media | Usar 2 keys separadas al rotar (§2.3) |
| 5 | En `~/.claude.json` hay en texto plano: API key de n8n, token de Supabase (`sbp_`) y token de GeeLark | Media | Archivo con ACL de usuario; aceptable en local, pero se actualiza al rotar |
| 6 | **Historial de git: limpio.** No hay secretos en ningún commit de ninguna branch | — | Nada que limpiar; no hace falta `git filter-repo` |
| 7 | Puerto 5678 publicado en todas las interfaces (`0.0.0.0` y `::`) | Media | Fase 3 |
| 8 | Docker Desktop estaba **apagado** al empezar esta sesión (n8n caído). Se arrancó; la renovación del token Shopify corrió sola al iniciar (ejecución 57, `success`, 2026-12-18 20:15 UTC) | Info | Riesgo 1 de PROJECT_STATUS (depende del inicio de sesión) |

Backup completo de n8n: **hecho y verificado** (§4).

## 1. Inventario de secretos

| Secreto | Dónde vive | ¿En git? | ¿Expuesto en chat? | ¿Rotar? |
|---|---|---|---|---|
| Authtoken ngrok | `%LOCALAPPDATA%\ngrok\ngrok.yml` (texto plano; ACL: SYSTEM, Administradores, ceehv). Copia vieja: `MI AGENTE\backups\ngrok.yml.20261121_121634.bak` | No (`ngrok.yml` está en `.gitignore`) | Sí | **Sí** |
| Client secret Shopify (`shpss_`) | n8n: `OkSSpZySsG00UK0E` (campo `body.client_secret` del JSON), `VEFwfxVaUk4jqARk` (campo `appSecretKey`, **lo usa el Shopify Trigger para validar el HMAC de los webhooks**), `BoXv1zjfyz0fs8Yq` "Shopify account" (OAuth2, `clientSecret`; no figuraba en PROJECT_STATUS). Los 3 tienen el mismo valor y el mismo client_id | No | Sí | **Sí** |
| Access token Shopify (`shpat_`) | n8n `VEFwfxVaUk4jqARk` (`accessToken`). Se regenera cada 20 h y caduca a las 24 h | No | Posible | Se invalida solo: tras rotar el client secret, el token viejo caduca en ≤ 24 h |
| API key n8n (JWT, `aud: public-api`, label `n8n-mcp`, creada 2026-11-20) | DB de n8n (`user_api_keys`); credencial `mgqDeGBdKxiQ5rXT`; `~/.claude.json` → MCP `n8n-mcp` → `N8N_API_KEY` | No | Sí | **Sí, la primera** |
| Supabase secret key (`sb_secret_…`, formato nuevo, **no** es el JWT `service_role` legacy) | Solo n8n `4OmNCiAwiUfzgR8m` (campo `serviceRole`) | No | No consta | Opcional |
| Supabase Personal Access Token (`sbp_`) | `~/.claude.json` → MCP `supabase` | No | No consta | Opcional (ver §2.4) |
| Gemini API key / SearchApi key | n8n `nHLUcrDMAuqcb3r6` / `dzAaaZNv4JxuQNpM` | No | No consta | No |
| Token GeeLark | `~/.claude.json` (argumento de `docker run -e`, visible en la lista de procesos) | No | Rotado el 2026-12-09 | No |
| Encryption key de n8n | `/home/node/.n8n/config` dentro del volumen `n8n_data` (no está en variables de entorno) + backup §4 | No | No | **No rotar** (rompe todas las credenciales) |

### Git (`git log --all -p`, 18 commits, branches `main`, `chore/project-status-infra`)

Patrones buscados: `shpat_ shpss_ shppa_ shpca_ sbp_ eyJ… AIza… authtoken secret token password api_key apikey service_role bearer`.
- 0 coincidencias de formato de secreto. Las 30 líneas con palabras clave son texto de documentación (nombres e IDs de credenciales).
- Archivos que alguna vez estuvieron en el repo: `.gitignore`, `AGENTS.md`, `DROPP_STRATEGIC_CONTEXT.md`, `Docs/03-estado.md`, `PROJECT_STATUS.md`, `README.md`, `download/REPORTE_ETAPA4.md`, `scripts/install-ngrok-service.ps1`, `scripts/shopify/finish_setup.py`. Ninguno con secretos (`finish_setup.py` lee el token del contenedor en tiempo de ejecución).
- Carpetas locales escaneadas (`MI AGENTE`, `HERRAMIENTAS`, sin `node_modules`/venvs/perfil de navegador): solo apareció el `.bak` de ngrok.

**No hace falta reescribir el historial.** Las credenciales expuestas lo fueron por el chat, no por GitHub.

## 2. Instrucciones de rotación

Reglas para todos los pasos: pegá los valores nuevos **solo** en la web del proveedor, en la UI de n8n (`http://localhost:5678`) o en un prompt oculto de PowerShell. Nunca en el chat ni como argumento visible de un comando (queda en el historial de PowerShell).

Orden recomendado: **2.3 (n8n) → 2.2 (Shopify) → 2.1 (ngrok) → 2.4 (Supabase, opcional)**.

### 2.1 ngrok

1. https://dashboard.ngrok.com/authtokens → **Add Tunnel Authtoken** (o "New Authtoken"). Copiá el valor.
2. PowerShell **como administrador** (el servicio corre como LocalSystem):
   ```powershell
   $ngrok = "C:\Users\ceehv\AppData\Local\Microsoft\WinGet\Packages\Ngrok.Ngrok_Microsoft.Winget.Source_8wekyb3d8bbwe\ngrok.exe"
   $cfg   = "$env:LOCALAPPDATA\ngrok\ngrok.yml"
   Copy-Item $cfg "C:\Users\ceehv\Desktop\MI AGENTE\backups\ngrok.yml.$(Get-Date -f yyyyMMdd_HHmm).bak"
   $s = Read-Host "Nuevo authtoken" -AsSecureString
   $t = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
   & $ngrok config add-authtoken $t --config $cfg
   Remove-Variable s, t
   & $ngrok config check --config $cfg
   Restart-Service ngrok
   Start-Sleep 10
   (Invoke-WebRequest https://footing-cradling-human.ngrok-free.dev/healthz -UseBasicParsing).StatusCode   # debe dar 200
   ```
   Si `/healthz` no da 200: `Get-Content "$env:LOCALAPPDATA\ngrok\ngrok-service.log" -Tail 30`. Para volver atrás: copiar el `.bak` recién creado sobre `ngrok.yml` y reiniciar el servicio.
3. Con el túnel funcionando, en el dashboard **borrá el authtoken viejo**. Comprobá que el dominio estático `footing-cradling-human.ngrok-free.dev` sigue asignado a tu cuenta (es de la cuenta, no del token).
4. Borrá los `.bak` de ngrok anteriores a la rotación (`MI AGENTE\backups\ngrok.yml.20261121_121634.bak`): contienen el token viejo, que ya no sirve.

### 2.2 Shopify (app N8N-INTEGRATION)

La app está en el **Dev Dashboard** (https://dev.shopify.com/dashboard), no en el Partner Dashboard clásico. Si el panel te deja tener dos secrets a la vez durante la rotación, usalo así no hay corte; si no, hacé los pasos 2–4 seguidos (el token actual sigue valiendo hasta 24 h, así que la tienda no se cae).

1. Dev Dashboard → app **N8N-INTEGRATION** → **Settings** → *Client credentials* → **Rotate / Generate new secret**. Copiá el secret nuevo. El client_id no cambia.
2. En n8n (`http://localhost:5678` → Overview → Credentials), actualizá las **3** credenciales:
   - `Shopify App Client Credentials` (`OkSSpZySsG00UK0E`): en el JSON, reemplazá solo el valor de `client_secret`.
   - `Shopify Access Token API` (`VEFwfxVaUk4jqARk`): campo **APP Secret Key**. No toques el access token.
   - `Shopify account` (`BoXv1zjfyz0fs8Yq`, OAuth2): campo **Client Secret**. No la usa ningún workflow; si no la necesitás, se puede borrar más adelante (requiere tu OK).
3. Workflow `Shopify - Renovar Access Token` (`SqtTp6pHFD1uyopA`) → **Execute workflow**. Debe terminar en verde. Eso pide un token nuevo con el secret nuevo.
4. Verificá los webhooks: hacé un pedido de prueba y comprobá que el workflow `Shopify Webhook - Pedidos` se ejecuta y aparece la fila en Supabase `orders`. Si la ejecución falla por HMAC, el campo APP Secret Key del paso 2 no coincide.
5. Si el panel dejó el secret viejo activo, **revocalo** ahora.

### 2.3 API key de n8n (hacer primero)

Hoy una sola key (`n8n-mcp`) sirve para el MCP y para el workflow de renovación. Pasamos a dos keys para poder revocar una sin romper la otra.

1. n8n → **Settings → n8n API → Create an API key**:
   - Key A, label `renew-shopify-token`. Si la pantalla te deja elegir scopes, marcá solo `credential:update` (más `credential:read`/`list` si lo pide).
   - Key B, label `claude-code-mcp`.
2. Credencial `n8n API (renovar token Shopify)` (`mgqDeGBdKxiQ5rXT`) → pegá la **key A**. Ejecutá `SqtTp6pHFD1uyopA` a mano: debe terminar en verde.
3. MCP de Claude Code con la **key B**, desde Git Bash, sin que el valor quede en el historial:
   ```bash
   cd "/c/Users/ceehv/Desktop/MI AGENTE"
   read -rs -p "Key B: " K; echo
   claude mcp remove n8n-mcp -s local
   MSYS_NO_PATHCONV=1 claude mcp add n8n-mcp -s local \
     -e MCP_MODE=stdio -e LOG_LEVEL=error -e DISABLE_CONSOLE_OUTPUT=true \
     -e N8N_API_URL=http://localhost:5678 -e N8N_API_KEY="$K" -e WEBHOOK_SECURITY_MODE=moderate \
     -- cmd /c npx -y n8n-mcp
   unset K
   claude mcp list   # n8n-mcp: Connected
   ```
   Las variables no secretas son las mismas que tiene hoy el MCP (comprobado en `~/.claude.json`).
4. Con todo funcionando, **borrá la key vieja `n8n-mcp`** en Settings → n8n API.

### 2.4 Supabase

Estado real (difiere de lo que suponía el pedido):
- El MCP de Claude Code **no usa `service_role`**. Usa un Personal Access Token (`sbp_`) con `--read-only` y `--project-ref=hbvrclclsegzccetcdxl`: el servidor MCP ejecuta el SQL en modo solo lectura.
- `service_role` (aquí, una *secret key* nueva `sb_secret_…`) está **solo en n8n** (`4OmNCiAwiUfzgR8m`). El objetivo "service_role solo en n8n" ya se cumple.
- Supabase no tiene "API keys de PostgREST de solo lectura": las keys son *publishable* o *secret*, y los permisos se controlan con roles de Postgres y RLS. No creé nada; el MCP ya es de solo lectura.

Recomendado (no urgente, ninguno consta como expuesto):
- El PAT da acceso de gestión a **toda la cuenta** (el flag `--read-only` solo limita este servidor MCP). Rotarlo: https://supabase.com/dashboard/account/tokens → *Generate new token* → actualizar el MCP como en 2.3 paso 3 (`SUPABASE_ACCESS_TOKEN`, mismos argumentos `--project-ref=hbvrclclsegzccetcdxl --read-only`) → revocar el viejo.
- Si querés rotar la secret key de n8n: Dashboard → Project Settings → API Keys → crear una *secret key* nueva → pegarla en `4OmNCiAwiUfzgR8m` → probar un insert → borrar la vieja.

### 2.5 Después de rotar

Avisame y verifico (sin leer valores): `/healthz` por ngrok, ejecución verde de `SqtTp6pHFD1uyopA`, `claude mcp list`, y que la key vieja de n8n ya no existe en `user_api_keys`.

## 3. Cambios en el repo (branch `security/audit`)

- `scripts/security/backup-n8n.sh`: backup repetible (workflows, copia consistente de SQLite con `VACUUM INTO` + `integrity_check`, credenciales cifradas, encryption key, `docker inspect`). Guarda **fuera del repo** por defecto. Probado el 2026-12-18 (exit 0).
- Este reporte y la actualización de `PROJECT_STATUS.md`.
- Sin push (pendiente de tu aprobación).

## 4. Fase 2 — Backup de n8n

Ubicación: `C:\Users\ceehv\Desktop\MI AGENTE\backups\n8n_full_20261218_1715\` (fuera del repo, ACL: SYSTEM, Administradores, ceehv). No lo puse en `backups/` del repo: aunque está en `.gitignore`, la regla del proyecto es no guardar secretos ahí.

| Componente | Archivo | Tamaño |
|---|---|---|
| Workflows (7) | `workflows/<id>.json` | 2,4 KB – 45 KB, todos > 0 |
| DB (SQLite) | `database/database.sqlite` | 2 998 272 B, `integrity_check = ok`, 7 workflows, 7 credenciales |
| Credenciales (cifradas) | `credentials/credentials_encrypted.json` | 4 164 B |
| Encryption key | `config/n8n_config_ENCRYPTION_KEY.json` | 56 B (key de 32 caracteres) |
| Config Docker | `config/docker_inspect_n8n.json`, `config/docker_run_n8n.sh` | 9 208 B / 385 B |
| Guía de restauración | `README.md` | — |

- No hay `docker-compose.yml`: el contenedor se creó con `docker run` (comando reconstruido en `docker_run_n8n.sh`). Única variable propia: `WEBHOOK_URL`. `N8N_ENCRYPTION_KEY` no está en el entorno; n8n la lee de `/home/node/.n8n/config`.
- **Verificación extra:** con la key del backup se descifraron las 7 credenciales del backup (7/7), sin mostrar valores. El backup es restaurable.
- No se restauró nada en el entorno principal.
- **Atención:** este backup contiene los secretos **viejos**. Después de rotar, hacé uno nuevo (`bash scripts/security/backup-n8n.sh`) y guardá una copia fuera del notebook (disco externo o nube **cifrada**, p. ej. un archivo 7z con contraseña). Hoy todos los backups están en el mismo disco que n8n.

## 5. Plan Fase 3 — Protección de webhooks (después de la rotación)

1. **Cerrar el editor y la API de n8n a internet** (lo más importante). Política de tráfico de ngrok en el túnel `n8n` que solo deje pasar `POST /webhook/*` (y `/healthz` si se usa para monitoreo) y devuelva 403 a todo lo demás. El editor sigue accesible en `http://localhost:5678`. Se prueba con curl a `/`, `/signin`, `/api/v1/...` (403) y un pedido de prueba (200).
2. **Puerto solo local:** recrear el contenedor con `-p 127.0.0.1:5678:5678` (mismo volumen `n8n_data`, backup previo con el script). Pendiente desde el 2026-11-21.
3. **HMAC de Shopify:** confirmar que el Shopify Trigger rechaza un POST sin firma o con firma falsa (prueba con curl). Requiere que el `appSecretKey` ya esté rotado.
4. **Otros webhooks futuros** (Form Trigger del research, Telegram): ponerles Header Auth o Basic Auth en el nodo, o dejarlos fuera de la allowlist de ngrok si solo se usan en local.
5. **Variables de endurecimiento de n8n** al recrear el contenedor: `N8N_BLOCK_ENV_ACCESS_IN_NODE=true`, y revisar `N8N_PUBLIC_API_DISABLED` (no, porque la usa la renovación vía localhost; la allowlist del punto 1 la deja fuera de internet).
6. **Idempotencia:** upsert por `shopify_order_id` en el workflow de pedidos (riesgo 8), para que los reintentos de Shopify no fallen.

Cada paso cambia la infraestructura en producción: se ejecuta solo con tu OK, con backup previo y con una prueba real de pedido.

## 6. Fase 3 — Ejecución (2026-12-18)

Rotación al empezar la Fase 3: **incompleta**. Solo cambió `OkSSpZySsG00UK0E`, y Shopify **rechaza** ese valor nuevo (`client_credentials` → HTTP 400) y sigue aceptando el viejo (HTTP 200). `VEFwfxVaUk4jqARk`, `BoXv1zjfyz0fs8Yq`, la API key de n8n y el authtoken de ngrok siguen con los valores viejos. Consecuencia: la próxima renovación de token (unas 20 h después de la ejecución 57) va a fallar.

| Tarea | Estado | Detalle |
|---|---|---|
| 1. ngrok solo `/webhook/*` | Config instalada, **falta reiniciar el servicio (admin)** | `ngrok.yml` migrado de `tunnels:` (obsoleto) a `endpoints:` con traffic policy: si la ruta no empieza por `/webhook/` y no es `/healthz` → 403. `ngrok config check` OK. Backup: `MI AGENTE\backups\ngrok.yml.pre-fase3_20261218_1752.bak` |
| 2. HMAC Shopify | **Ya existe de forma nativa**; no se agregó nodo Code | El Shopify Trigger (n8n 2.46.6) calcula HMAC-SHA256 del raw body con `appSecretKey` y descarta la petición si no coincide o si faltan las cabeceras. Probado: POST con firma falsa y POST sin cabeceras → 0 ejecuciones. n8n responde 200 (no 401) |
| 3. Idempotencia | **Bloqueada** | El dominio del proyecto Supabase `hbvrclclsegzccetcdxl` no resuelve en DNS (probablemente pausado). Los pedidos no se están guardando |
| 4. Error → Telegram | Creado `OM7SdBV7WivIZACk` (inactivo) | Falta credencial Telegram + Chat ID. Después: poner este workflow como *Error Workflow* en los workflows activos |

Por qué no el nodo Code del pedido original: después del Shopify Trigger no llega el raw body (solo el JSON ya parseado), así que no se puede recalcular el HMAC; la respuesta HTTP ya la dio el trigger, así que tampoco puede devolver 401; y obligaría a escribir el secret dentro del nodo. Devolver 200 a peticiones falsas es lo habitual: no le da información al atacante. Un 401 real exige reemplazar el Shopify Trigger por Webhook + verificación + Respond to Webhook y registrar el webhook a mano en Shopify.

Upsert (cuando Supabase vuelva): el nodo Supabase de n8n no tiene operación upsert. Plan: `ALTER TABLE public.orders ADD CONSTRAINT uq_shopify_order_id UNIQUE (shopify_order_id);` (en el SQL editor; el MCP es de solo lectura) y reemplazar el nodo por HTTP Request a `POST /rest/v1/orders?on_conflict=shopify_order_id` con `Prefer: resolution=merge-duplicates`, usando la credencial `4OmNCiAwiUfzgR8m`.
