# PROJECT_STATUS — DROPP

## INSTRUCCIONES PARA AGENTES DE IA

1. **Al iniciar cada sesión:** leer este archivo completo antes de ejecutar cualquier acción.
2. **Al finalizar cada sesión:** actualizar las secciones afectadas y añadir una entrada nueva en la *Bitácora de sesiones*.
3. **Nunca borrar historial.** Las entradas antiguas de la bitácora no se editan ni se eliminan; las correcciones se registran como entradas nuevas.
4. **Nunca escribir secretos aquí** (tokens, API keys, client secrets, contraseñas, authtokens). Solo nombres e IDs de credenciales.
5. **No marcar nada como completado sin verificarlo** con una prueba real; indicar cómo se verificó.
6. No modificar ni eliminar workflows, credenciales o integraciones funcionales sin autorización y sin copia de seguridad.
7. Si una tarea requiere permisos de administrador, detenerse, preparar los comandos y pedir autorización. No eludir permisos.
8. No reiniciar Windows ni cerrar procesos críticos sin autorización.
9. No desactivar Windows Defender, actualizaciones de seguridad ni otros mecanismos de seguridad.
10. **Sincronización git obligatoria.** Después de cualquier cambio técnico relevante en este archivo, ejecutar `git add PROJECT_STATUS.md && git commit -m "<descripción>" && git push`. El GitHub repo (https://github.com/igadgetslove10/n8n-auto-dropp.git) es la fuente que cualquier AI debe poder leer.
11. **No confiar en memoria de sesiones anteriores.** Cualquier AI (Claude, Z Code, Gemini, ChatGPT, etc.) que arranque una sesión nueva DEBE leer este archivo completo antes de responder. La bitácora (§8) es el historial confiable; la memoria del modelo NO lo es.
12. **AGENTS.md como referencia rápida.** Para el stack actual, reglas de operación y workflows activos sin tener que leer PROJECT_STATUS.md completo, ver `AGENTS.md` en la raíz del repo.

---

## 1. Objetivo del proyecto

DROPP es un negocio de dropshipping internacional sobre Shopify, automatizado con n8n. El objetivo es que pedidos, inventario, proveedores (AutoDS), base de datos (Supabase), reportes y notificaciones (Telegram) funcionen de forma autónoma, supervisados por un orquestador multiagente.

Estado actual: **fase de infraestructura e integración base** — el flujo Shopify → n8n → Supabase para pedidos nuevos funciona de extremo a extremo.

## 2. Arquitectura

```mermaid
flowchart LR
    S[Shopify<br/>fm4utx-r2.myshopify.com] -- webhook orders/create --> N[ngrok<br/>servicio Windows<br/>footing-cradling-human.ngrok-free.dev]
    N -- localhost:5678 --> D[n8n<br/>contenedor Docker]
    D -- insert --> SB[(Supabase<br/>public.orders)]
    D -- cada 20 h: client_credentials --> S
    D -- PATCH credencial --> D
    subgraph Notebook Acer Nitro AN515-55 - Windows 11 Pro
        N
        DD[Docker Desktop<br/>WSL2] --> D
    end
```

| Componente | Detalle | Arranque |
|---|---|---|
| Equipo | Acer Nitro AN515-55, i5-10300H, ~16 GB RAM, Windows 11 Pro 10.0.26300 | — |
| ngrok | v3.39.13, ejecutable en ruta de winget (`%LOCALAPPDATA%\Microsoft\WinGet\Packages\Ngrok.Ngrok_...\ngrok.exe`). Config `%LOCALAPPDATA%\ngrok\ngrok.yml`, túnel `n8n` → `localhost:5678`, dominio estático `footing-cradling-human.ngrok-free.dev`. Log: `%LOCALAPPDATA%\ngrok\ngrok-service.log` | Servicio Windows `ngrok`, cuenta LocalSystem, inicio automático retrasado, recuperación: reinicio a 5 s / 15 s / 60 s (reset 24 h). **Arranca sin inicio de sesión.** |
| Docker Desktop | Backend WSL2 (distro `docker-desktop`). Sin `com.docker.service` | Clave `HKCU\...\Run` → **solo tras iniciar sesión de usuario** |
| n8n | Imagen `n8nio/n8n`, contenedor `n8n`, volumen `n8n_data:/home/node/.n8n`, puerto `0.0.0.0:5678`, `WEBHOOK_URL=https://footing-cradling-human.ngrok-free.dev/` | `restart=unless-stopped` (depende de Docker Desktop) |
| Supabase | Tabla `public.orders`, RLS activo, `service_role` con SELECT/INSERT/UPDATE/DELETE | Cloud |
| Shopify | Tienda `fm4utx-r2`, moneda **USD** (cambiada de ARS a USD el 2026-11-24). App Dev Dashboard **N8N-INTEGRATION** (grant `client_credentials`, token 24 h). Webhook id `2110917378284`, API `2026-10` | Cloud |

**Energía (plan Equilibrado `381b4222-f694-41f0-9685-ff5bb260df2e`):**

| Ajuste | Enchufado (AC) | Batería (DC) |
|---|---|---|
| Cerrar tapa | No hacer nada | Suspender |
| Suspender tras | Nunca | 15 min |
| Hibernar tras | Nunca | 60 min |
| Apagar pantalla tras | 10 min | 5 min |

## 3. Credenciales (solo nombres e IDs — nunca valores)

| ID n8n | Nombre | Uso |
|---|---|---|
| `VEFwfxVaUk4jqARk` | Shopify Access Token API | Shopify Trigger y API. El `accessToken` se rota automáticamente cada 20 h |
| `OkSSpZySsG00UK0E` | Shopify App Client Credentials | Custom auth para pedir el token (client_credentials), dominio permitido `fm4utx-r2.myshopify.com` |
| `mgqDeGBdKxiQ5rXT` | n8n API (renovar token Shopify) | API pública de n8n (`http://localhost:5678/api/v1`) para actualizar la credencial anterior |
| `BoXv1zjfyz0fs8Yq` | Shopify account (OAuth2) | Sin uso en workflows. Guarda el mismo client_id/client secret que `OkSSpZySsG00UK0E` (descubierta en la auditoría 2026-12-18) |
| `4OmNCiAwiUfzgR8m` | Supabase | Insert en `orders` |
| `nHLUcrDMAuqcb3r6` | Gemini | Borradores de agentes IA |
| `dzAaaZNv4JxuQNpM` | SearchApi | Borradores de agentes IA |

Otros secretos fuera de n8n: authtoken de ngrok (en `ngrok.yml`, perfil del usuario). Copias de seguridad con secretos en `C:\Users\ceehv\Desktop\MI AGENTE\backups\` (fuera del repo, ACL restringida). **No copiar al repositorio.**

## 4. Workflows de n8n

| ID | Nombre | Estado | Función |
|---|---|---|---|
| `PR54fGQkhKgwaWZU` | Shopify Webhook - Pedidos | **Activo** | Shopify Trigger `orders/create` → Supabase create en `orders` (`shopify_order_id`, `order_number`, `total_usd`, `currency`, `customer_email`, `financial_status`, `ordered_at`). Verificado con pedido firmado real |
| `SqtTp6pHFD1uyopA` | Shopify - Renovar Access Token | **Activo** | Schedule cada 20 h → POST token Shopify → PATCH `/api/v1/credentials/VEFwfxVaUk4jqARk` (`isPartialData`). Reintentos ×3. Verificado con ejecución real |
| `Ha6u0tTOifNmQBNh` | Reporte diario de pedidos Supabase (plantilla 4406) | Inactivo (borrador) | Agente Gemini + herramientas Supabase + Gmail |
| `KtE0RxKUEXAcpK1f` | Shopify MCP Server + Asistente (plantilla 12296) | Inactivo (borrador) | 8 errores de validación (p. ej. `MISSING_MCP_ENDPOINT`) |
| `IdFQYxr9nxv56ACM` | My workflow | Inactivo | Chat trigger + agente Gemini |
| `hNwyHv5LQAJ8GVNq` | Research - Productos Ganadores (US/USD) | Inactivo | Form Trigger + Gemini 2.5-flash + SearchApi (HTTP Request directo) + Supabase. Pipeline determinista: 3 llamadas SearchApi por producto, máx 15 por run. profit_analysis con gross_margin, profit_before_ads, profit_after_ads. Sin nodos Shopify. Modelo `gemini-3.5-flash` desde 2026-11-23 (2.5-flash retirado). Corte antes de SearchApi si no hay ideas válidas (`gemini_ideas_failed`). AliExpress vía engine `aliexpress_search` (páginas `/item/`). Análisis Gemini en bucle con reintentos (20 s) y fallback de modelo. `dry_run` + `ideas_override` para previsualizar queries. Run 3 (ejec. 32): 3 discarded `no_us_trend`; créditos = `run_stats` (9). `source_url` corregido después del run, pendiente de verificar en un run 4 |
| `B4sFMVncptK3CbgL` | TEMP - Verificaciones (modelos Gemini / creditos SearchApi) | Inactivo | Temporal: consulta `/api/v1/me` de SearchApi (créditos, gratis). No borrar sin autorización |

### Herramientas de video (fuera de n8n, 2026-12-03)

| Herramienta | Ubicación | Estado |
|---|---|---|
| MoneyPrinterTurbo 1.3.11 (commit `5c6f14f`) | `C:\Users\ceehv\Desktop\HERRAMIENTAS\MoneyPrinterTurbo` (fuera del repo) | Instalado, WebUI verificada (`/_stcore/health` 200 en `http://127.0.0.1:8501`). `config.toml` creado (ignorado por su git): `llm_provider=gemini`, `gemini_model_name=gemini-3.5-flash`, `video_source=pexels`, subtítulos Edge. **Faltan `gemini_api_key` y `pexels_api_keys`** (el usuario las carga en la WebUI). Arranque: `webui.bat` (usa `.venv` con Python 3.13). Aún no generó ningún video |
| Skills de video (Claude Code) | `.agents/skills/` + symlinks en `.claude/skills/` (sin commitear, como `agent-browser`) | `melvynx/video-agent-skills` (15 skills) y `Vibha-Ramprakash/claude-video-effects` (`effects`, venv propio listo). `pireel/pireel` no es una skill (sin SKILL.md): no instalado |
| `scripts/video/render_product_short.py` | Repo | Montaje 9:16 propio (Pillow + ffmpeg): Ken Burns, punch-in + shake en el hook, subtítulos palabra por palabra. Usado para `jar_opener_v1` |

## 5. Infraestructura verificada

| Verificación | Resultado | Fecha |
|---|---|---|
| Servicio `ngrok` | `Running`, `StartMode=Auto`, `DelayedAutoStart=True`, `LocalSystem`, 1 proceso | 2026-11-21 |
| Reinicio del servicio (prueba de recuperación) | Túnel vuelve, `/healthz` HTTP 200 | 2026-11-21 |
| Túnel `n8n` | `https://footing-cradling-human.ngrok-free.dev` → `http://localhost:5678`, `/healthz` 200 | 2026-11-21 |
| Tapa cerrada + enchufado | Prueba física correcta (informada por el usuario) | 2026-11-21 |
| Copia del plan de energía | `backups\powerplan_equilibrado_post_20261121.pow` (8192 B, estado ya modificado) | 2026-11-21 |
| n8n | Contenedor `Up`, `restart=unless-stopped` | 2026-11-21 |

### Capacidades instaladas (2026-12-01)

- **agent-browser 0.45.0** (Vercel Labs): npm global + Chrome for Testing 158.0.8127.91 + skill en `.claude/skills/agent-browser` (local, sin commitear). Verificado: `open` + `snapshot` + `screenshot` de example.com. El primer arranque dio timeout (os error 10060); el segundo intento funcionó. **No probado con TikTok.**
- **yt-dlp 2026.11.23** (winget `yt-dlp.yt-dlp`). Verificado con un video corto de YouTube (usando `--js-runtimes node`; sin ese flag yt-dlp avisa de que falta un runtime JS para YouTube). **Descarga de TikTok sin probar: falta URL del usuario.**
- **ffmpeg 9.1** (winget `Gyan.FFmpeg`, instalado hoy; antes no estaba). Verificado: extracción de 1 frame/s de un video sintético y merge de yt-dlp.
- **Visión nativa de Claude Code:** verificada leyendo el screenshot de example.com desde archivo. No se probó pegar una imagen en el chat.
- yt-dlp y ffmpeg están en el PATH de usuario: abrir una terminal nueva para usarlos.
- **2026-12-04: agent-browser bloqueado** por Control de aplicaciones (ver §6, riesgo 13). Reemplazo: **Playwright CLI 0.1.25** (`npm i -g @playwright/cli`, paquete oficial de Microsoft) + skill global en `~/.claude/skills/playwright-cli`. Verificado: `open` + `snapshot` + `close` de example.com y lectura de páginas de AliExpress. Usa el Chrome instalado (no lo bloquea Smart App Control).

### Shopify (estado al 2026-12-04; lo actual en la bitácora 2026-12-05 (3))

- **Scopes del token** (app N8N-INTEGRATION, credencial `VEFwfxVaUk4jqARk`), actualizados el 2026-12-04: `read/write_products`, `read/write_inventory`, `read/write_orders`, `read_locations`, `read/write_content`, `read/write_online_store_navigation`, `read/write_publications`.
- La API REST `products.json` en `2026-10` devuelve una lista vacía (count sí funciona): usar **GraphQL Admin**.
- Tienda **sin contraseña** (`password_enabled=false`): es pública. Location `gid://shopify/Location/97884930284`.
- Productos: 2 (ver bitácora 2026-12-04), **publicados en la Tienda online** ($29.99 / compare-at $39.99). Páginas legales y menús creados (bitácora 2026-12-04 (3)).

### Skills y herramientas (al 2026-12-05)

- **CLIs:** Playwright CLI 0.1.25, yt-dlp 2026.11.23, ffmpeg 9.1, skills CLI 1.10.1 (`npx skills`), Higgsfield CLI 1.2.2 (`higgsfield`/`hf`, npm global `@higgsfield/cli`), `@shopify/dev-mcp` 1.19.3 (npm global).
- **Skills del proyecto (27)**, en `.agents/skills` y `.claude/skills` (sin commitear):
  - Video (`Melvynx/video-agent-skills`, 15): broll, clips, codex-images, editing, insta-audit, outliers, pourquoi-acheter-editing-ia-pro, publish, short-editing, short-translate, steal, studio-script, studio-setup, vox, youtube-editing.
  - `effects` (Vibha-Ramprakash/claude-video-effects).
  - `agent-browser` (vercel-labs; el binario está bloqueado por Windows, ver riesgo 13).
  - `find-skills` (vercel-labs/skills, 4,7M installs). Nueva el 2026-12-05.
  - Higgsfield (`higgsfield-ai/skills`, 9): brandkit, faceless-video, generate, marketplace-cards, product-photoshoot, soul-id, video-explainer, websites, youtube-thumbnail. Nuevas el 2026-12-05.
- **Skills globales:** `playwright-cli` (`~/.claude/skills`).
- **Plugins de Claude Code:** `shopify-ai-toolkit@claude-plugins-official` 2.1.2 (activado, scope user; skills `shopify` y `ucp`, hooks PostToolUse y UserPromptSubmit). Desactivados: `caveman`, `n8n-mcp-skills`.
- **MCPs (5, todos conectados)**, configurados en el proyecto `MI AGENTE` (scope local): `n8n-mcp`, `supabase` (read-only), `context7`, `shopify-dev-mcp` (`cmd /c shopify-dev-mcp`) y el conector de claude.ai Claude Docs.
- **Higgsfield:** no tiene servidor MCP; la integración es el CLI más las skills. Login OAuth hecho y workspace "Private" seleccionado: plan **free**, **10 créditos**. **Pendiente de pago** (Plus, $25/mes según el brief; precio no verificado). **MAGI-2 NO es gratis:** `generate cost magi_2` estima 12,5 créditos por video de texto.

## 6. Riesgos y problemas conocidos

1. **n8n depende del inicio de sesión.** Docker Desktop arranca desde `HKCU\Run`; tras un reinicio (p. ej. Windows Update) n8n queda caído hasta que el usuario inicia sesión, aunque ngrok sí arranque. Alternativa futura: VPS.
2. **En batería, cerrar la tapa suspende** el equipo y corta el servicio.
3. **Sobrecalentamiento** con la tapa cerrada (Nitro AN515-55). Usar superficie dura y vigilar temperaturas.
4. **Valor previo de LIDACTION desconocido** (se cambió antes de leerlo). El `.pow` guardado refleja el estado *posterior*; los valores previos del resto están en `backups\powerplan_valores_previos_20261121.txt`.
5. **Secretos expuestos en el chat** de sesiones anteriores: authtoken ngrok, client secrets de las dos apps de Shopify, API key de n8n. **Pendiente rotarlos.** **Auditoría 2026-12-18:** es UN solo client secret de Shopify (app N8N-INTEGRATION), guardado en 3 credenciales (`OkSSpZySsG00UK0E`, `VEFwfxVaUk4jqARk` campo APP Secret Key, `BoXv1zjfyz0fs8Yq`). Git limpio. Instrucciones de rotación en `download/SECURITY_AUDIT_REPORT.md`.
6. **Puerto 5678 publicado en `0.0.0.0`** (toda la red local).
7. **`total_usd` guarda importes en ARS** (la tienda usa ARS). Falta conversión o renombrar columna. **RESUELTO 2026-11-24:** la tienda pasó a USD, así que la columna ya no guarda ARS. El cambio de moneda lo informó el usuario; no consta una verificación con pedido real posterior.
8. **Insert sin upsert:** reintentos de Shopify pueden chocar con `shopify_order_id` único (fallo en vez de duplicado).
9. **El servicio usa el exe de la ruta de winget**; un `winget upgrade` que cambie la ruta rompería el servicio.
10. **`ngrok-service.log` sin rotación.**
11. **`settings-store.json` de Docker dice `AutoStart=False`** pero existe la clave Run; no verificado cuál prevalece.
13. **Control de aplicaciones de Windows bloquea ejecutables nuevos** (os error 4551, 2026-12-03): el Python 3.11 que descarga `uv` y el exe de `agent-browser` (que funcionaba el 2026-12-01). No se desactivó. Detalle en `download/BLOCKED_ACTIONS.log`.
14. **El producto "Jar Opener" de la investigación es en realidad un abridor de LATAS** (`aliexpress.us/item/3256807619118033.html`, título "Abridor de latas eléctrico automático de un solo toque"; las 5 imágenes muestran latas). El video v1 se adaptó a latas con OK del usuario. El nombre en Supabase y en los assets sigue diciendo "jar".
15. **El editor de n8n y la API pública `/api/v1` son accesibles desde internet** por el túnel ngrok (verificado 2026-12-18: `/signin` 200, `/api/v1/workflows` 401 sin key). Con la API key expuesta en el chat, n8n es controlable desde fuera hasta rotarla. Fase 3: allowlist de ngrok solo para `/webhook/*`.
12. **El repo no tiene `.gitignore`.** **RESUELTO:** existe desde el commit `4f9386a` (cubre `backups/`, `.env`, `*.bak`, `*.pow`, `*.log`); verificado el 2026-12-01 con `git ls-files`.

## 7. Pendientes / próximos pasos

- [ ] Rotar secretos expuestos (ngrok, Shopify ×2, n8n API key) y actualizar credenciales n8n. Pasos en `download/SECURITY_AUDIT_REPORT.md` §2; orden: n8n API key → Shopify (3 credenciales) → ngrok.
- [ ] Fase 3 (después de rotar): allowlist de ngrok solo para `/webhook/*`, puerto 127.0.0.1, prueba de HMAC. Plan en el reporte §5.
- [ ] Backup nuevo tras rotar (`scripts/security/backup-n8n.sh`) y copia cifrada fuera del notebook.
- [ ] Decidir sobre la dependencia de sesión (aceptar, auto-login, o migrar n8n a VPS).
- [ ] Upsert en el workflow de pedidos. (Lo de moneda / `total_usd` quedó resuelto el 2026-11-24 con el cambio a USD; ver §6, riesgo 7.)
- [x] Añadir `.gitignore` (backups, `.env`, `*.bak`, `*.pow`). Existe desde el commit `4f9386a`; verificado el 2026-12-01 con `git ls-files`.
- [ ] Limitar el puerto de n8n a `127.0.0.1:5678` (requiere recrear el contenedor; planificar con copia del volumen).
- [x] Workflow `hNwyHv5LQAJ8GVNq`: cambiar modelo Gemini, cortar el flujo si no hay ideas, corregir el orden de `rejection_reason`, contar llamadas reales. Hecho el 2026-11-23 y verificado con la ejecución 28.
- [x] Workflow `hNwyHv5LQAJ8GVNq`: Trends "not enough data" → `no_us_trend`; contador real; bucle de reintento y fallback Gemini; engine `aliexpress_search` y `clean()` sin `URL`. Hecho el 2026-11-23 (run 3 / verificación offline).
- [ ] Run 4 (~9 créditos) para verificar `source_url` en una ejecución real (requiere autorización).
- [ ] Añadir una query de Trends corta (`trends_query`) separada de `search_query` (requiere autorización).
- [x] UPDATE de `source_url` en las 3 filas del run 3. Hecho el 2026-11-27 y verificado vía MCP.
- [ ] Decidir el borrado del workflow temporal `B4sFMVncptK3CbgL`.
- [ ] Siguientes fases de la *GUIA DROPP*: AutoDS, Telegram, reporte diario, orquestador.
- [x] **Publicar los 2 productos en la Tienda online**: hecho el 2026-12-04 por API (verificado en navegador).
- [x] **Páginas legales + navegación**: creadas el 2026-12-04 por API (verificado en navegador). Pendiente: revisar los textos (plantillas, no asesoría legal) y decidir si se añade "About Us" al menú (la página `about-us` del tema existe).
- [ ] **Limpiar páginas viejas del tema** que duplican las nuevas: `contact`, `return-policy`, `terms-and-conditions`, `faqs`, `track-order` (no están en los menús).
- [ ] Revisar las fichas: precio de referencia $49.99 (compare-at) sin historial real de ese precio; claims no verificados del proveedor que se quitaron de la descripción (ver bitácora 2026-12-04).

## 8. Bitácora de sesiones

### 2026-11-20
- Instalado ngrok (winget 3.3.1 → `ngrok update` 3.39.13); túnel a 5678 con dominio estático.
- n8n en Docker con `WEBHOOK_URL` y volumen `n8n_data`.
- Creada app Shopify N8N-INTEGRATION (client_credentials) y credencial `VEFwfxVaUk4jqARk`.
- Workflow `PR54fGQkhKgwaWZU` (orders/create → Supabase). Primeras ejecuciones con 403 de Supabase; resuelto con GRANT a `service_role` hecho por el usuario. Prueba firmada correcta; fila de prueba eliminada.
- Workflow `SqtTp6pHFD1uyopA` de renovación de token cada 20 h, ejecutado y verificado.

### 2026-11-21
- Ajustes de energía aplicados (tabla en §2). `powercfg /export` falló sin admin (0x522); valores previos anotados en `backups\powerplan_valores_previos_20261121.txt`.
- `ngrok.yml` ampliado con túnel `n8n` y log (copia previa en `backups\ngrok.yml.20261121_121634.bak`).
- n8n `restart` cambiado de `no` a `unless-stopped`.
- Creado `scripts/install-ngrok-service.ps1`. Ejecutado por el usuario como administrador: detuvo el ngrok manual (PID 24456), instaló el servicio, prueba de reinicio OK (log `%LOCALAPPDATA%\ngrok\install-service.log`).
- Usuario exportó el plan de energía como admin (`powerplan_equilibrado_post_20261121.pow`) y verificó físicamente tapa cerrada + enchufado.
- Auditoría de solo lectura: servicio, túnel, backups y contenedor verificados.
- Carpeta `Scrips` renombrada a `scripts`. Creado este `PROJECT_STATUS.md`.

### 2026-11-23
- Recuperado contenedor n8n real (volumen n8n_data). n8n-old-novolume parado (no borrado).
- Workflow SqtTp6pHFD1uyopA (renovación token Shopify): añadido Manual Trigger para permitir ejecución CLI. Backup en C:\Users\ceehv\Desktop\MI AGENTE\backups\workflow_SqtTp6pHFD1uyopA_20261123_120603.json.
- Token Shopify renovado manualmente vía CLI (expires_in 86399, scopes write_inventory,write_orders,write_products). Conexión verificada con lectura real de producto 15613411393772.
- SQL ejecutado en Supabase: GRANT SELECT/INSERT/UPDATE en products y suppliers a service_role; índices únicos uq_products_source_url y uq_suppliers_name_platform creados. Este último sin lower() para soportar on_conflict upsert.
- Workflow hNwyHv5LQAJ8GVNq "Research - Productos Ganadores (US/USD)" construido, inactivo, validado (0 errores).
- Cambios de diseño vs spec original:
  - Pipeline determinista en vez de AI Agent (presupuesto SearchApi limitado).
  - HTTP Request directo a SearchApi en vez de community node (no exponía google_trends ni amazon engines).
  - AliExpress reemplaza Amazon como tercera búsqueda (necesita coste de proveedor real).
  - Índice suppliers sin lower() (on_conflict no soporta expresiones).
  - shipping_cost_usd = 0 válido (envío gratis en AliExpress común).
  - image_license siempre restricted/unknown (imágenes de Google Shopping no son comercialmente seguras).
  - Supplier frecuentemente "AliExpress (unverified seller)" con metadata.supplier_verified=false.
- Ejecución de prueba Etapa 4: nicho kitchen gadgets, 3 productos, 40% / USD 15.
- Resultados: **FALLIDA.** Ejecución n8n 23 (CLI, 24 s, status success). Ambos nodos Gemini devolvieron 404: `models/gemini-2.5-flash is no longer available to new users` (la API sugiere `gemini-3.8-flash`). Sin ideas, el run siguió con 1 item vacío: Shopping y Trends dieron 400 (`Missing required parameter q.`) y AliExpress dio 200 con `q="undefined ..."` (≈1 crédito gastado, quedan ≈99). Resultado: 0 candidate, 0 discarded, 1 incomplete. Verificado vía Supabase MCP: 0 filas en `products` y 0 en `suppliers`. Workflow NO modificado; el cambio de modelo queda pendiente de autorización. Detalle en `download/REPORTE_ETAPA4.md` y `download/BLOCKED_ACTIONS.log`.
- Fallos de manejo de errores detectados: el fallo de Gemini en las ideas no corta el flujo; el orden de `rejection_reason` da `search_failed` en vez de `parser_failed`; `run_stats.searchapi_calls` vale siempre 3.
- Nada publicado en Shopify. Nada creado en AutoDS.
- **Fixes autorizados aplicados a `hNwyHv5LQAJ8GVNq`** (backup `C:\Users\ceehv\Desktop\MI AGENTE\backups\workflow_hNwyHv5LQAJ8GVNq_20261123_145412.json`):
  - Modelo verificado con `GET /v1beta/models` y una prueba real de structured output. `gemini-3.8-flash` daba 503 "high demand" y `gemini-2.5-pro` daba 404, así que se eligió **`gemini-3.5-flash`**. Reintentos Gemini 3, espera 5 s.
  - Nuevo Code `Parsear y validar ideas` + IF `¿Hay ideas válidas?` (la rama false va a `Resumen` con `gemini_ideas_failed`).
  - Nuevo orden de `rejection_reason` (9 valores). Los fallos con título conocido se insertan como `discarded`.
  - `run_stats` con conteo real (`searchapi_calls`, `searchapi_success`, `gemini_calls`, `tokens_used`).
  - Validación: 0 errores, 0 avisos.
- Creado el workflow temporal `B4sFMVncptK3CbgL` (verificar modelos y créditos SearchApi). No borrado, por regla.
- **Run 2 (ejecución 28, 37 s):** 3 ideas, 3 filas insertadas, todas `discarded` (`search_failed` ×2 porque Trends devolvió "not enough data"; `parser_failed` ×1 por un 503 de Gemini tras 3 intentos). 0 candidate. Fórmulas de `profit_analysis` verificadas a mano: OK.
- Créditos SearchApi según el panel `/api/v1/me`: 96 antes → 84 después (12 consumidos). `run_stats` dice 11; las peticiones HTTP detectadas son 9. El run 1 consumió 4 (100 → 96).
- Ningún producto aprobable. Detalle en `download/REPORTE_ETAPA4.md`.
- **Fixes del run 3 autorizados** (backup `C:\Users\ceehv\Desktop\MI AGENTE\backups\workflow_hNwyHv5LQAJ8GVNq_20261123_160400.json`; aplicados con `n8n import:workflow` + MCP; validación 0 errores / 0 avisos):
  - Trends "not enough data" → `no_us_trend`.
  - `retryOnFail=false` explícito en los nodos SearchApi: los reintentos de n8n no actúan con `onError=continue`. Ahora el contador cuenta 1 por respuesta.
  - Bucle explícito de análisis Gemini (Loop Over Items + Wait 20 s; 3.5-flash ×3, luego 3.6 / 3.7 / 2.5-pro), porque `waitBetweenTries` está limitado a 5 s en n8n 2.46.6.
  - AliExpress pasa al engine `aliexpress_search`, solo enlaces `/item/`, y `source_url` debe ser uno de ellos.
  - Modo `dry_run` / `ideas_override`.
- Dry-run: 0 créditos. Queries revisadas (en el reporte). Run 3 con esas mismas ideas.
- **Run 3 (ejecución 32, 57 s):** 3 discarded, `no_us_trend` ×3 (Trends sin datos en las 3 queries de 4–5 palabras). Créditos 84 → 75 = 9 = `run_stats.searchapi_calls` ✅. Gemini 3/3 al primer intento. Fórmulas de `profit_analysis` OK en los 3.
- **Bug latente encontrado:** el sandbox de Code nodes no tiene `URL` (`URL is not defined`). `clean()` devolvía null siempre, así que `source_url` era null y la deduplicación no funcionaba desde la creación del workflow. Corregido con regex y verificado en el sandbox real y offline sobre el run 3 (3/3 URLs `/item/` válidas). **Run 4 no lanzado** (requiere autorización). Las filas del run 3 siguen con `source_url` null.
- `/api/v1/me` de SearchApi no consume créditos. Quedan **75**.
- `Parámetros de prueba` quedan en `dry_run=true`.

### 2026-11-27
- UPDATE de `source_url` ejecutado por el usuario en el SQL Editor (UPDATE 3) sobre las 3 filas del run 3 (ejecución 32), filtrando por `id`. URLs verificadas vía Supabase MCP (read-only):
  - Jar Opener (b9e6b0ad...) → aliexpress.us/item/3256807619118033.html
  - Glass Rinser (a5fc0da8...) → aliexpress.us/item/3256806811035402.html
  - Salad Spinner (8e44f84a...) → aliexpress.us/item/3256804517692811.html
- `metadata.source_url_fixed = true` en las 3. El fix de `clean()` está verificado offline; falta validarlo en un run 4 real.
- Run 2 (filas de la ejecución 28) sin tocar: `source_url` sigue null y no tienen el flag. La query original filtraba por la ventana 18:00–20:00, que habría marcado también estas filas, así que se cambió el filtro a `id`.

### 2026-12-01
- Añadido `DROPP_STRATEGIC_CONTEXT.md` (decisiones estratégicas, roadmap de 30 días y la regla expandida de §11: buscar solución en tools/repos/skills antes de construir).
- Corrección de 4 discrepancias de documentación entre este archivo y `AGENTS.md`. Resultado: 3 resueltas, 1 pendiente.
  - **Moneda (resuelta).** La tienda usa USD desde 2026-11-24 (antes ARS). §2 actualizado y riesgo 7 de §6 marcado como resuelto. Se basa en el cambio informado por el usuario; no consta un pedido real en USD que lo confirme.
  - **`.gitignore` (resuelta).** Existe desde el commit `4f9386a`. Verificado con `git ls-files` y leyendo el archivo (cubre `backups/`, `.env`, `*.bak`, `*.pow`, `*.log`). Riesgo 12 de §6 y pendiente de §7 marcados como hechos.
  - **Fechas y estado de `AGENTS.md` (resuelto).** Estado actual pasado a 2026-12-01: trial de AutoDS vence ~2026-12-23, promo de Shopify y PayPal conectado y activo (datos tomados de `DROPP_STRATEGIC_CONTEXT.md`).
  - **Créditos SearchApi (PENDIENTE).** El número real no se pudo verificar porque n8n estaba caído (punto siguiente). Siguen vigentes los dos datos previos: 75 (2026-11-23, este archivo) y ~60 (2026-11-24, `AGENTS.md`). Para cerrarla: levantar n8n, ejecutar el workflow temporal `B4sFMVncptK3CbgL` (`/api/v1/me`, no consume créditos) y anotar el resultado aquí y en `AGENTS.md`.
- **n8n caído (hallazgo, no corregido).** A las 18:21 Docker Desktop no estaba corriendo: `docker ps` falla, `localhost:5678/healthz` no responde y el túnel público de ngrok devuelve 502 (el servicio `ngrok` sí está `RUNNING`). Docker respondió por última vez a las 09:47 del mismo día (`docker-desktop.exe.log`); la máquina lleva encendida desde 2026-11-27 09:31, así que no fue por un reinicio. Mientras siga así no se ejecutan `PR54fGQkhKgwaWZU` (webhook `orders/create`) ni `SqtTp6pHFD1uyopA` (renovación del token cada 20 h). No se arrancó Docker Desktop (requiere autorización). Detalle en `download/BLOCKED_ACTIONS.log`.
- Dato para el riesgo 11: la clave `HKCU\...\CurrentVersion\Run` tiene la entrada `Docker Desktop` y `settings-store.json` sigue con `AutoStart=false`. Sigue sin verificarse cuál prevalece.
- `DROPP_STRATEGIC_CONTEXT.md` no se actualizó en esta sesión: su §6 y su "Trial clock" aún describen las 4 discrepancias como abiertas.
- **Instalación de capacidades para análisis de TikTok** (otra sesión de Claude Code, mismo día): agent-browser, yt-dlp y ffmpeg instalados; visión verificada. Detalle y límites en §5. `.gitignore` ampliado con `*.mp4`, `*.webm`, `*.png` y `test_video.*`. Pendiente: test de yt-dlp y agent-browser con una URL real de TikTok.

### 2026-12-03
- **MoneyPrinterTurbo instalado** en `C:\Users\ceehv\Desktop\HERRAMIENTAS\MoneyPrinterTurbo` (clon de `harry0703/MoneyPrinterTurbo`, v1.3.11, commit `5c6f14f`). Requisitos ya presentes: Python 3.13.14, Git 2.56.1, ffmpeg 9.1. `uv` 0.13.12 instalado con `pip install --user uv`.
  - `uv sync --frozen` falló: Windows (Control de aplicaciones) bloqueó el Python 3.11 que descarga uv. Se usó el Python 3.13 existente (el proyecto pide >=3.11). Dependencias OK (imports de streamlit 1.66.1, moviepy, edge_tts verificados).
  - `config.toml` desde `config.example.toml`: proveedor Gemini (`gemini-3.5-flash`, porque el default `gemini-3.1-pro-preview` no es free tier), Pexels, subtítulos Edge. `git check-ignore` confirma que está ignorado.
  - API keys: `gemini_api_key` (nueva, NO la de `nHLUcrDMAuqcb3r6`) y `pexels_api_keys`, **pendientes**: el usuario las carga en la WebUI, no en el chat. Ningún video generado aún con MoneyPrinterTurbo.
  - WebUI verificada: `http://127.0.0.1:8501/_stcore/health` → 200.
- **Skills de video** instaladas con `npx skills add` en este repo (sin commitear): `melvynx/video-agent-skills` (15) y `Vibha-Ramprakash/claude-video-effects` (`effects`). `pireel/pireel` falla (`SKILLS_NO_VALID_SKILLS`: es una app, no una skill). Se leyeron antes de instalar. Las alertas de los escáneres (Snyk "CRITICAL" en `effects`) se revisaron: son publicidad en el README y pasos que instalan herramientas externas (p. ej. Treg en `publish`); no hay código malicioso.
- **Primer video: `assets/videos/jar_opener_v1.mp4`** (no se versiona: `*.mp4` está en `.gitignore`). 1080×1920, H.264 30 fps + AAC, 21,1 s, 6,2 MB. Verificado con ffprobe y revisando cuadros extraídos.
  - El enlace de AliExpress es un abridor de **latas** (ver §6, riesgo 14). El usuario eligió adaptar el guion a latas: "POV: your grandma can finally open cans alone again…". Sin precio ni "3 segundos" (no verificados).
  - 5 imágenes de 1200×1200 sacadas de `imagePathList` de la página (curl), porque `agent-browser` quedó bloqueado por Windows. URLs en `scripts/video/jar_opener_v1/urls.txt`. Licencia de las imágenes del proveedor: sin verificar.
  - Voz Edge TTS `en-US-AriaNeural` (+5 %), con tiempos por palabra. Montaje con `scripts/video/render_product_short.py`: zoom suave, punch-in + sacudida en el hook, subtítulos Anton con la palabra activa en amarillo, tarjeta final "LINK IN BIO", audio a -14 LUFS. Sello verde "ONE TOUCH" (efecto `reject-stamp` de la skill `effects`) en "press one button". Sin música (se recomienda sumar un sonido en tendencia desde TikTok).
- Bloqueos registrados en `download/BLOCKED_ACTIONS.log`.

### 2026-12-04
- n8n `Up` (Docker arrancado manualmente por el usuario, según el brief). `/healthz` 200 verificado.
- **Playwright CLI 0.1.25 instalado** como reemplazo de agent-browser (bloqueado por Smart App Control). Verificado con example.com. Ver §5.
- **Token de Shopify** leído de la credencial `VEFwfxVaUk4jqARk` con `n8n export:credentials --decrypted` dentro del contenedor, guardado solo en un archivo temporal del scratchpad (borrado al terminar). `shop.json` → 200 (tienda "Mi tienda", USD, plan basic). No se creó Custom App.
- **Productos demo eliminados: 20** (no 30+; 10 títulos duplicados, todos del 2026-11-20, 0 pedidos en la tienda). Backup completo previo (GraphQL, con descripciones, variantes y URLs de imágenes) en `C:\Users\ceehv\Desktop\MI AGENTE\backups\shopify_products_before_delete_20261204.json` (fuera del repo). Borrado con `productDelete`; `productsCount` = 0 verificado.
- **Producto 1: One-Touch Electric Can Opener** — ID `15668262043884`, handle `one-touch-electric-can-opener-effortless-hands-free-can-opening-for-arthritis-relief`. $29.99 / compare-at $49.99, SKU `CAN-OPN-001`, stock 50, 4 imágenes del proveedor (READY). Es abridor de **latas** (AliExpress 3256807619118033; no jar opener).
  - Descripción ajustada: se quitaron los datos del brief no confirmados por el proveedor ("4x AA", "12 oz", "smooth-edge", "all can sizes", "auto-stop", material). Se añadió lo verificado: tamaño 6.5 x 1.96 in (imagen del proveedor), baterías no incluidas (reseña).
- **Producto 2: Orthopedic Cervical Memory Foam Pillow** — ID `15668262076652`, handle `orthopedic-cervical-memory-foam-pillow-neck-pain-relief-spine-alignment`. $29.99 / compare-at $49.99, SKU `CVL-PLW-001`, stock 50, 4 imágenes del proveedor (READY).
  - La página AliExpress 1005013100799743 dice "no existe" desde AR, pero su HTML trae 6 imágenes (descargadas). Las imágenes muestran **60 x 35 x 11.5/7.5 cm y 950 g** (el brief decía 50x30x8/10 cm y 1.2 lb): se corrigió y el peso de envío se puso en 2.1 lb. Color blanco y negro. Se quitaron "hypoallergenic", "washable cover" y "tension headaches" (no verificados).
- **Ambos productos ACTIVE pero NO publicados en la Tienda online** (`publishedAt` null, storefront 404): el token no tiene `write_publications`.
- **Páginas legales (5) y navegación: NO creadas.** El token no tiene `read/write_content` ni `write_online_store_navigation`. Textos listos para pegar en `docs/legal/shopify_pages.md` (plantillas con placeholders; revisar antes de publicar).
- Imágenes guardadas en `assets/products/can-opener/` (5) y `assets/products/cervical-pillow/` (6), con `source_urls.txt`.
- Detalle de bloqueos en `download/BLOCKED_ACTIONS.log`.

### 2026-12-04 (2)
- **Scopes de la app N8N-INTEGRATION: NO actualizados (bloqueado).** No hay `shopify.app.toml` ni Shopify CLI en la máquina (la app es del Dev Dashboard web) y el Dev Dashboard pide login (verificado con Playwright). El token sigue con 6 scopes (`read/write_products`, `read/write_inventory`, `read/write_orders`), verificado de nuevo.
- Por eso **siguen pendientes**: publicar los 2 productos en la Tienda online (404), las 5 páginas legales y los menús.
- **Compare-at price cambiado de $49.99 a $39.99** en ambos productos (`productVariantsBulkUpdate`, respuesta verificada: price 29.99 / compareAtPrice 39.99).
- Nuevo `scripts/shopify/finish_setup.py`: con los scopes nuevos publica los productos, crea o actualiza las 5 páginas desde `docs/legal/shopify_pages.md` y configura `main-menu` (Home, Shop, Contact) y `footer` (5 páginas). Valores por defecto: email = customer email de la tienda (`--email` para cambiarlo), dirección "Available upon request", ley de Argentina. `--dry-run` probado; las operaciones GraphQL se validaron contra el schema (solo ACCESS_DENIED).
- Para destrabar: el usuario entra en dev.shopify.com → app N8N-INTEGRATION → nueva versión con los scopes `write_publications`, `write_content`, `write_online_store_navigation`, `read_locations` → release → aprobar en la tienda. Luego ejecutar el workflow `SqtTp6pHFD1uyopA` (renueva el token con los scopes nuevos) y `python scripts/shopify/finish_setup.py`.

### 2026-12-04 (3)
- El usuario añadió los scopes en dev.shopify.com. Verificados en el token: `write_publications`, `write_content`, `write_online_store_navigation`, `read_locations` (+ lecturas).
- Túnel ngrok verificado: `https://footing-cradling-human.ngrok-free.dev` → `localhost:5678`, coincide con `WEBHOOK_URL` de n8n; responde HTTP 200 desde fuera.
- `python scripts/shopify/finish_setup.py` ejecutado sin errores:
  - **2 productos publicados** en la Tienda online (`publishablePublish`).
  - **Páginas**: creadas `privacy-policy`, `terms-of-service`, `refund-policy`, `contact-us` (plantilla `contact`); `shipping-policy` ya existía y se **sobrescribió** con el texto nuevo. Email de soporte = customer email de la tienda, dirección "Available upon request", ley Argentina.
  - **Menús**: `main-menu` = Home, Shop, Contact; `footer` = las 5 páginas.
- Verificación: `curl` recibe 403 ("Verifying your connection", el anti-bot de Shopify), así que se comprobó con Playwright (navegador real): los 2 productos y las 5 páginas cargan, y el header y el footer muestran los menús nuevos. Precios confirmados: 29.99 / 39.99.
- Quedan páginas viejas del tema (`contact`, `return-policy`, `terms-and-conditions`, `faqs`, `track-order`, `about-us`) fuera de los menús. El nombre público de la tienda sigue siendo "Mi tienda".

### 2026-12-05
- **Verificación:** contenedor n8n `Up 2 days`, `localhost:5678/healthz` 200, ngrok `/healthz` 200. Shopify: los 2 productos ACTIVE y publicados (2026-12-04 22:00 UTC), stock 50 cada uno. Moneda de la tienda: USD.
- **Markets: NO configurado (bloqueado).** El token no tiene `read_markets` ni `write_markets` (ACCESS_DENIED). No se pudo leer ni crear el mercado US. Instrucciones manuales: Admin → Settings → Markets → añadir mercado "United States" (moneda USD, productos incluidos). Después, en Settings → Shipping and delivery, crear una zona US con tarifa gratis ($0). Alternativa: añadir `read_markets` y `write_markets` a la app N8N-INTEGRATION en dev.shopify.com. Argentina no se tocó.
- **6 páginas viejas borradas** con `pageDelete`: Track Order, Terms and Conditions, Return Policy, FAQs, About Us, Contacto. Quedan las 5 nuevas y `data-sharing-opt-out` ("Tus opciones de privacidad", la genera Shopify).
- **Nombre de la tienda: NO cambiado.** `PUT /shop.json` → 406 (el recurso es de solo lectura por API). Manual: Settings → General → Store name → "DROPP".
- **Descripciones HTML** subidas a los 2 productos con `productUpdate` (marquesina, hero con 29.99/39.99, beneficios, FAQ en `<details>`, CTA). Backup previo: `C:\Users\ceehv\Desktop\MI AGENTE\backups\shopify_descriptions_before_html_20261205.json`.
  - **Se omitió la sección de reseñas** del brief ("Loved by Thousands" / "Real Results" con 6 reseñas de 5 estrellas con nombre). No hay clientes ni pedidos: serían reseñas inventadas, prohibidas por la regla de la FTC sobre reseñas falsas (2024). Añadirlas cuando haya reseñas reales (p. ej. con una app de reviews).
  - **Las descripciones NO se ven en la tienda.** Verificado con Playwright: el texto nuevo solo aparece en el JSON-LD. La plantilla de producto del tema no tiene bloque "Descripción" y muestra texto de demo ("Packed with cutting-edge features…", "Why You'll Love It", "About Us"). Para arreglarlo: Online Store → Themes → Customize → plantilla Products → Default product → añadir el bloque "Description" y quitar o editar los bloques de demo. Por API haría falta el scope `write_themes`, que el token no tiene.
- **Hero del tema "Play Your World": sin cambiar.** Mismo motivo (editor de temas o `write_themes`).
- La CTA "Link in bio" del brief queda dentro de la página de producto; conviene cambiarla por algo como "Order today", porque ahí no tiene sentido.

### 2026-12-05 (2)
- **Instalación de herramientas.** Detalle en §5, "Skills y herramientas".
  - Instalado: skill `find-skills`, plugin `shopify-ai-toolkit` (marketplace oficial), Higgsfield CLI 1.2.2 con login OAuth y 9 skills, y el MCP `shopify-dev-mcp`. Antes de instalar se leyeron el código y los scripts: el postinstall de Higgsfield baja `hf.exe` de los releases de GitHub y verifica el SHA-256. En las skills, el `curl | sh` solo corre si falta el CLI.
  - `shopify-dev-mcp` daba timeout con `npx -y` (el paquete pesa 21 MB y npx lo reinstalaba en cada arranque, con errores EPERM al limpiar). Se resolvió con `npm i -g` y apuntando el MCP al binario global.
  - **No instalado:** `khadinakbarlabs/shopify-app-builder` (3–6 installs, menos que el mínimo de 100).
  - **Búsquedas de la Fase 5: 0 instaladas.** Motivos:
    - `cheaper-inference/omniroute` (3 skills, ~1,6K installs): necesitan un servidor OmniRoute, que no está instalado.
    - `winsorllc/upgraded-carnival@model-router` (101): es para el agente "pi", en un repo de poca confianza.
    - "ponytail short code": ninguna llega a 100 installs.
    - "graphify": `project-map-builder` (111) ya no está en su repo.
    - "memory session": `claude-mem@mem-search` necesita el worker de claude-mem; `claude-supermemory@super-search` necesita una cuenta de Supermemory; `sentimony@session-learnings` ya no está en su repo; `ecc@ck` agrega un hook SessionStart y `remember` y `skillopt-sleep` editan la memoria o el `CLAUDE.md`. Las tres últimas se solapan con la memoria automática de Claude Code y con la regla de este archivo, así que se dejan a decisión del usuario.
- Bloqueos registrados en `download/BLOCKED_ACTIONS.log`.

### 2026-12-05 (3) — Configuración completa de Shopify (tienda "Liftly")
- **ngrok** verificado: servicio RUNNING, `/healthz` público 200, n8n local 200.
- **Shopify CLI 5.2.1** instalado (`npm i -g @shopify/cli`). El login exige una terminal interactiva: se abrió una ventana cmd y el usuario aprobó en el navegador. La app N8N-INTEGRATION se vinculó con `shopify app config link --client-id=d71bbcb1d1e41c02196f12295741c1f8` en `C:/Users/ceehv/Desktop/HERRAMIENTAS/shopify-app/shopify.app.toml` (fuera del repo). El client_id está en la credencial n8n `OkSSpZySsG00UK0E`.
- **33 scopes** en el TOML, con `shopify app deploy --allow-updates` → versión `n8n-integration-6` publicada. La tienda tiene que aprobarlos: se abrió `admin.shopify.com/store/fm4utx-r2/oauth/install?client_id=...` en Playwright (perfil persistente `HERRAMIENTAS/playwright-shopify-profile`, con login hecho por el usuario) y se hizo clic en "Actualizar". Token renovado con `SqtTp6pHFD1uyopA` → **37 scopes** (33 más las lecturas implícitas).
  - `n8n execute` choca con el puerto 5679 del contenedor; usar `docker exec -e N8N_RUNNERS_BROKER_PORT=5699 -e N8N_PORT=5698 n8n n8n execute --id=...`.
- **Nombre: "Liftly"**, cambiado con Playwright en Settings → General → Store details (la API no tiene mutación para esto). Verificado por API. Las páginas privacy-policy y terms-of-service decían "DROPP" y se pasaron a "Liftly".
- **Markets:** el mercado US ya existía ("Estados Unidos", ACTIVE). Se renombró "United States" y se le fijó moneda base USD (`marketUpdate`). Argentina sin cambios. Sin catálogos: los productos de la Tienda online se venden en todos los mercados.
- **Envíos:** zona "United States" (US, todas las provincias) con "Free Shipping" a $0 USD, 7–15 días hábiles, en el General profile (`deliveryProfileUpdate`). La zona AR "Domestic" sigue con 5555 ARS.
- **Idioma por defecto del storefront: inglés** (antes español; cambiado con Playwright en Settings → Languages). `<html lang="en">` verificado.
- **Tema** "Build Your Store Theme" (MAIN `190751146220`). **Backup:** duplicado sin publicar `191354405100` ("BACKUP 2026-12-05 before Liftly edits"). Cambios con `themeFilesUpsert`:
  - Portada: hero "Everyday Solutions for Everyday Problems" / "Free shipping to US • 30-day returns" / "Shop Now" → `/collections/all-products`. Se quitó el slide 2 (parlante). Nueva sección featured-collection "Shop Our Products". Las franjas pasan a "FREE SHIPPING TO US / 30-DAY RETURNS / SECURE CHECKOUT" (antes "SITEWIDE SALE"). Beneficios reescritos ("Why Shop With Liftly"). **Ocultas** (no borradas): multirow y video del parlante, y testimonios inventados.
  - Producto: **bloque `description` añadido**, así que el HTML de los productos ya se ve. Entrega estimada 7–15 días (antes 10–20). **Ocultos:** estrellas "4.8 (345 Reviews)" y reseñas "TechWorld Electronics" (falsas), emoji benefits, collapsibles, rich text y tabla comparativa de demo. **Bundles desactivados:** venía preseleccionado "Buy 4" y "Buy 2 −20 %" sin ningún descuento real en Shopify (el precio mostrado no coincidía con el cobrado). Ahora la cantidad arranca en 1.
  - Colores: negro #1a1a1a, rojo #e74c3c, blanco #ffffff (color schemes 1–5 y colores legacy). Fuentes: Poppins 600 (títulos) e Inter 400 (texto). Verificado en el navegador.
  - Footer: texto "About Us" reescrito para Liftly. Se quitaron los links sociales de placeholder ("x"). Menú footer sin duplicados: 5 páginas más "Your Privacy Choices" (se sacaron del menú, sin borrarlas, las Shop Policies duplicadas, Legal Notice y Contact Information).
- **Colección "All Products"** (`all-products`) con los 2 productos, publicada en la Tienda online.
- **"Link in bio" → "Order today"** en los 2 productos.
- Verificado con Playwright: portada, los 2 productos (HTML visible y sin reseñas falsas) y footer.
- **Pendiente (no se tocó):** la imagen del hero (`banner1.jpg`) sigue siendo una foto de electrónica de demo y el logo del header es el del tema de demo. Hace falta una imagen y un logo de Liftly. La sesión de admin queda guardada en `HERRAMIENTAS/playwright-shopify-profile` (borrar la carpeta para cerrarla).

### 2026-12-10 — Imágenes del Can Opener para GeeLark
- Las 5 imágenes de `assets/products/can-opener/` ya medían 1200x1200, pero eran borrosas y con artefactos JPEG (fotos de proveedor reescaladas).
- Upscayl **no está instalado** (app de escritorio; App Control de Windows bloqueó antes otros .exe descargados). Fallback con Pillow: filtro mediana 3 → Lanczos a **2160x2160** → UnsharpMask (r=2, 80 %, t=3), JPEG q95. Salida en `assets/products/can-opener/upscaled/` (5 archivos). Verificado abriendo `01-in-use.jpg`: más limpia, sin detalle nuevo (no es un upscale por IA).
- Elegidas para image-to-video en GeeLark: **primera** `upscaled/01-in-use.jpg` (producto sobre lata cerrada); **última** `upscaled/02-three-steps.jpg` (paso 3: tapa levantada junto a la lata abierta). Ninguna foto muestra exactamente "lata abierta con el producto al lado" como escena limpia; 02 es una infografía con texto.
- Las imágenes no se commitearon (`assets/` sigue sin trackear).

### 2026-12-11 — Herramientas de navegador + candidato "Protector facial desechable"
- **Chrome DevTools MCP** 1.16.0 añadido en scope local de MI AGENTE con `--autoConnect` (usa el Chrome real; requiere tildar `chrome://inspect/#remote-debugging`). `claude mcp list`: ✔ Connected.
- **Browser Use**: skill `browser-use` (solo esa, de 6 del repo; las otras son Cloud pago/x402) en `MI AGENTE/.claude/skills/`. CLI `browser-use` 1.0.12 en venv `HERRAMIENTAS/browser-use-venv` (no está en PATH). App Control no lo bloqueó. Verificado conectando al Chrome del usuario.
- Extraído el candidato `3444ac7b2cf7fff3539782cc` de cursodropshippinggratis.com (sesión AutoDS del usuario): **Protector facial desechable** (visera para ducha con extensiones de pestañas). Precio sugerido $25.95; competencia $19.99–$29.95 (media $26.47); coste+envío $4.74 (10pcs) / $8.14 (100pcs); nota 64. El sitio **no trae hooks ni ideas de video escritos**: se generan en Orgánico/Meta Ads con un asistente (Claude Pro + Higgsfield). Inconsistencia del sitio: el análisis dice coste $4.90 y margen $21.05; el calculador usa $8.14 y $17.81.

### 2026-12-18 — Auditoría de seguridad (Fase 1) y backup completo de n8n (Fase 2)
- Branch `security/audit`. Reporte: `download/SECURITY_AUDIT_REPORT.md`. No se modificó ni borró ninguna credencial ni workflow.
- **Git:** `git log --all -p` (18 commits) sin secretos. No hace falta `filter-repo`. Único secreto en archivos locales: `MI AGENTE/backups/ngrok.yml.20261121_121634.bak` (token viejo de ngrok).
- **Credenciales:** 7 en n8n (había 6 en §3; se añadió `BoXv1zjfyz0fs8Yq`). El client secret de Shopify está repetido en 3. La API key de n8n (label `n8n-mcp`) es la misma en el MCP y en `mgqDeGBdKxiQ5rXT`. El MCP de Supabase usa PAT `sbp_` + `--read-only` (no `service_role`); `service_role` está solo en n8n y es una secret key nueva `sb_secret_`.
- **Riesgo nuevo 15:** el editor y la API de n8n se ven desde internet por ngrok.
- Docker Desktop estaba apagado al empezar (n8n caído). Se arrancó; la renovación del token Shopify corrió al iniciar (ejecución 57, success).
- **Backup:** `MI AGENTE/backups/n8n_full_20261218_1715/` (workflows 7, SQLite con `VACUUM INTO` e `integrity_check` ok, credenciales cifradas, encryption key de `/home/node/.n8n/config`, `docker inspect` + `docker_run_n8n.sh`). Verificado: todos los archivos > 0 y la key descifra 7/7 credenciales. No hay docker-compose.
- Nuevo `scripts/security/backup-n8n.sh` (probado, exit 0).
- Pendiente: el usuario rota los secretos; después, verificación y Fase 3.

### 2026-12-18 (2) — Verificación de la rotación: NO aplicada
- Branch `security/audit` subida a GitHub con OK del usuario.
- El usuario informó que rotó, pero la verificación (comparando solo si los valores son iguales, sin mostrarlos, contra el backup `n8n_full_20261218_1715`) da **todo igual que antes**: authtoken de ngrok (`ngrok.yml` sin cambios desde el 2026-11-21), client secret de Shopify en las 3 credenciales, API key de n8n (solo existe la key `n8n-mcp`; la usan la credencial `mgqDeGBdKxiQ5rXT` y el MCP).
- Shopify todavía acepta el secret viejo (`client_credentials` → HTTP 200) y el túnel de ngrok funciona sin errores de autenticación: los secretos viejos siguen vigentes.
- Pendiente: hacer la rotación según `download/SECURITY_AUDIT_REPORT.md` §2 y volver a verificar.

### 2026-12-18 (3) — Fase 3: protección de webhooks
- Rotación otra vez verificada: **incompleta**. Solo cambió `OkSSpZySsG00UK0E` y Shopify rechaza el valor nuevo (HTTP 400); el viejo sigue aceptado (200). Sin corregir, la renovación del token fallará en la próxima ejecución (unas 20 h después de la ejecución 57).
- **ngrok:** `ngrok.yml` migrado a `endpoints:` con traffic policy (403 salvo `/webhook/*` y `/healthz`). Validado con `ngrok config check`. Backup `MI AGENTE/backups/ngrok.yml.pre-fase3_20261218_1752.bak`. **Pendiente: `Restart-Service ngrok` como admin** y verificar.
- **HMAC:** el Shopify Trigger ya lo valida (código de n8n 2.46.6 revisado). POST con firma falsa y sin cabeceras → 0 ejecuciones (n8n responde 200). No se agregó nodo Code.
- **Supabase:** el dominio de `hbvrclclsegzccetcdxl` no resuelve (probablemente pausado). Los pedidos no se guardan. Upsert/UNIQUE bloqueados hasta reactivarlo.
- **Nuevo workflow** `OM7SdBV7WivIZACk` "Error Alert → Telegram" (inactivo; falta credencial Telegram y Chat ID).
- Detalle en `download/SECURITY_AUDIT_REPORT.md` §6.

### 2026-12-19 — Pedidos: upsert por HTTP Request (borrador, sin publicar)
- Supabase volvió a responder (`hbvrclclsegzccetcdxl`). La URL que pasó el usuario (`hbvrclsczgezzcctcdxi`) no existe: es un error de tipeo. La tabla es `orders`, no `pedidos`.
- `orders.shopify_order_id` ya tiene UNIQUE, dos veces (`orders_shopify_order_id_key` y `unique_shopify_order_id`, redundante). No hizo falta `ALTER TABLE`.
- Workflow `PR54fGQkhKgwaWZU` (**borrador**; producción sigue con la versión publicada anterior): el HTTP Request que había agregado el usuario (URL inválida entre corchetes, clave publishable escrita en el nodo, body de prueba, insert duplicado) se reemplazó por **"Upsert pedido en Supabase"**: POST `/rest/v1/orders?on_conflict=shopify_order_id`, `Prefer: resolution=merge-duplicates,return=minimal`, credencial `4OmNCiAwiUfzgR8m`, 3 reintentos. Se mapean 13 columnas, incluidas `customer_name`, `ship_country`, `subtotal_usd`, `shipping_usd`, `fulfillment_status` y `raw` (payload completo). Se quitó el nodo Supabase "Insertar pedido en Supabase" (copia en el backup `n8n_full_20261218_1715`).
- Verificado sin escribir datos: GET con la credencial → 200; POST upsert sin `shopify_order_id` → 400 `23502` (la URL, la auth y `on_conflict` son aceptados). `n8n_validate_workflow`: 0 errores.
- **Renovación del token Shopify FALLÓ** (ejecución 58, 2026-12-19 12:48 UTC): `OkSSpZySsG00UK0E` sigue con el secret que Shopify rechaza. El token vence alrededor de las 20:15 UTC del 2026-12-19.
- Pendiente: publicar el workflow y probar con un pedido real; corregir `OkSSpZySsG00UK0E`.

### 2026-12-19 (2) — Credencial Shopify restaurada y token renovado
- Con autorización del usuario: `OkSSpZySsG00UK0E` restaurada al client secret anterior (descifrado del backup `n8n_full_20261218_1715`) vía PATCH parcial `/api/v1/credentials` → 200. Se mantuvieron `allowedDomains` y `allowedHttpRequestDomains`. Backup previo: `n8n_full_20261219_1404`.
- Renovación `SqtTp6pHFD1uyopA` ejecutada a mano (`n8n execute`) → `success` (2026-12-19 17:05 UTC); la huella del access token cambió.
- Verificado: GraphQL Admin `2026-10` con el token nuevo → 200, tienda "Liftly" (`fm4utx-r2`), 2 productos.
- La rotación del client secret de Shopify sigue **pendiente**: el valor que se intentó cargar el 2026-12-18 no era válido. Para rotar hay que actualizar las 3 credenciales (`OkSS`, `VEFw` APP Secret Key, `BoXv`) y probar.

### 2026-12-19 (3) — Workflow de pedidos publicado
- `PR54fGQkhKgwaWZU` publicado con OK del usuario (activeVersionId `85a79ad8-63c1-4fda-9228-802e45a776c3`): Shopify Trigger → "Upsert pedido en Supabase" (HTTP Request, `on_conflict=shopify_order_id`, merge-duplicates). Verificado con `n8n_get_workflow` en modo `active`.
- La suscripción de Shopify sigue igual: `WebhookSubscription/2110917378284`, `ORDERS_CREATE` → `https://footing-cradling-human.ngrok-free.dev/webhook/b7e2d4a1-9c3f-4a6e-8d21-5f0c7a9e3b42/webhook` (ruta permitida por la nueva política de ngrok).
- Pendiente: pedido de prueba real para verificar el insert de punta a punta.
