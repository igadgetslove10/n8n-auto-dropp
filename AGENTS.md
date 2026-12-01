# AGENTS.md — Guía para cualquier AI que trabaje en DROPP

## Stack actual
- n8n (Docker, localhost:5678, webhook URL https://footing-cradling-human.ngrok-free.dev/)
- Supabase (https://hbvrclclsegzccetcdxl.supabase.co)
- Shopify (fm4utx-r2.myshopify.com, USD desde 2026-11-24, PayPal conectado y activo)
- AutoDS (trial 30 días desde 2026-11-23)
- SearchApi (créditos sin verificar: ~60 al 2026-11-24, 75 al 2026-11-23 según bitácora; verificación pendiente)
- Higgsfield (70 videos disponibles vía socio)
- Gemini 3.5-flash (credencial nHLUcrDMAuqcb3r6 en n8n)

## Reglas de operación
- NO crear nodos Shopify ni AutoDS sin autorización explícita.
- NO cambiar status de products a approved/published — decisión humana.
- NO rotar secretos ni credenciales sin autorización.
- NO borrar workflows existentes.
- NO desactivar RLS en Supabase.
- Si algo se rompe fuera de lo esperado, DETENERSE y registrar en download/BLOCKED_ACTIONS.log.

## Workflows activos
- PR54fGQkhKgwaWZU: Shopify webhook orders/create → Supabase (activo)
- SqtTp6pHFD1uyopA: Shopify token renewal cada 20h (activo, con Manual Trigger añadido)
- hNwyHv5LQAJ8GVNq: Research workflow (inactivo, en fixes — modelo cambiado a gemini-3.5-flash)
- B4sFMVncptK3CbgL: TEMP verificaciones de créditos SearchApi (no borrar)

## Contexto del proyecto
- Para detalles completos, bitácora y pendientes: ver PROJECT_STATUS.md
- Para prompts y planes futuros: se crean en download/ cuando se necesiten.

## Estado actual (2026-12-01)
- Fase: semana 1 del roadmap (setup y primer producto). Próximo: ship Jar Opener manualmente.
- Candidate listo para publicar: Jar Opener (margin 78.9%, profit_after_ads $8.39, supplier AliExpress Choice 4.9★, 1082 vendidos). Listing completo en DROPP_STRATEGIC_CONTEXT.md §4.
- AutoDS: trial de 30 días desde 2026-11-23, vence ~2026-12-23 (quedan ~3 semanas).
- Shopify: promo $1/mes por 3 meses desde ~2026-11-27. PayPal conectado y activo (USD).
- SearchApi: número real pendiente de verificación. El 2026-12-01 no se pudo consultar /api/v1/me porque n8n estaba caído (Docker Desktop cerrado). Al levantar n8n: ejecutar el workflow temporal B4sFMVncptK3CbgL (gratis) y actualizar aquí.
- Pendiente inmediato: instalar agent-browser + yt-dlp + MoneyPrinterTurbo, procesar 5 productos TikTok para el batch (esperando screenshots), backup de la laptop. Detalle en DROPP_STRATEGIC_CONTEXT.md §3 y §7.
