# DROPP — Contexto Estratégico y Decisiones

> Archivo complementario a PROJECT_STATUS.md. Contiene las decisiones estratégicas, acuerdos y plan actualizado de la conversación con Z.ai (web chat) hasta 2026-12-01.
> Z Code debe leer este archivo DESPUÉS de PROJECT_STATUS.md y AGENTS.md para tener el contexto completo.

## 1. Decisiones estratégicas confirmadas

### Mercado objetivo
- **Mercado principal: Estados Unidos (USD)**. Razones: sin burocracia (no VAT/GST/Responsible Person), suppliers con depósito US (envío doméstico, sin aduana), infraestructura dropshipping madura.
- **EU: fase futura (mes 4+)**. Requiere Responsible Person (€200/año) + VAT OSS + CE marking. No ahora.
- **LatAm: fase futura (mes 6+)**. Argentina es el mercado más burocrático para importados. Chile + México primero.
- **Tienda Shopify**: cambiada de ARS a USD el 2026-11-24. PayPal conectado y activo (cuenta i.gadgetslove10@gmail.com).

### Pago
- **Ahora: PayPal** (conectado, activo, USD). Comisión ~2% Shopify + 2.9%+$0.30 PayPal = ~4.9%+$0.30 por venta.
- **Futuro: LLC en US (doola/Firstbase)** cuando acumules $300+ profit. Costo ~$300-400 setup + $200/año. Desbloquea Stripe/Shopify Payments. Migración de PayPal → Stripe en ese momento.

### Tráfico
- **TikTok orgánico primero** (0 costo, mayor autenticidad, mejor para algoritmo TikTok).
- **Meta Ads después** cuando un producto muestre tracción orgánica. Budget inicial $20-30/día sobre el producto ganador.
- **NO ads universales con reglas arbitrarias**. CPA max calculado desde margen de cada producto.

### Arquitectura de agentes
- **Hermes (Telegram bot): NO construir ahora.** Fase 2 (mes 2-3) cuando haya 5+ productos y volumen de decisiones que justifique automatizar.
- **Arquitecto de Stack: NO construir ahora.** Fase 3 (mes 4+) cuando haya revenue estable.
- **Guardián (ciberseguridad): NO construir ahora.** Fase 2 cuando haya secretos rotados y webhook en producción.
- **Research Agent: ya construido** (hNwyHv5LQAJ8GVNq). En fixes, 80% funcional.
- **Listing Workflow: construir en mes 2** cuando tengas 3+ productos publicados manualmente.
- **Operations Workflow: construir en mes 3** cuando tengas pedidos reales.

### Stack de herramientas
- **Claude Code (Pro $20/mes)**: builder actual. Ya tiene MCPs configurados (n8n, Supabase).
- **Z Code (desktop, glm-5.4 Max)**: cerebro estratégico. Para planning, research, análisis. Paralelo a Claude Code.
- **NO migrar a Z Code Pro ($56/mes)** hasta tener Hermes + multi-agent real (mes 3+).
- **NO pagar Higgsfield**. Stack gratuito: MoneyPrinterTurbo + Voicebox + Google Flow.
- **VPS Hetzner CX22 (€4/mes)**: migrar cuando consigas PC prestada o confirmes el VPS. Resuelve el problema de la laptop inestable.

## 2. Presupuesto y gastos

### Presupuesto disponible: $120-200
| Item | Costo | Estado |
|---|---|---|
| VPS Hetzner CX22 | €4/mes (~$4.5/mes) | Pendiente de contratar |
| Dominio .com | $12/año | Pendiente |
| MoneyPrinterTurbo | $0 (open-source) | Pendiente de instalar |
| agent-browser | $0 (open-source) | Pendiente de instalar |
| yt-dlp | $0 (open-source) | Pendiente de instalar |
| Meta Ads (cuando lance Jar Opener) | $20-30/día | Reservar $30-50 inicial |
| Pedido Jar Opener a casa (para videos reales) | $7 | Opcional |
| **Total setup** | ~$25-30 | |
| **Reserva para ads** | $30-50 | |
| **Reserva imprevistos** | $50-100 | |

### Costos recurrentes (mes 2+)
| Item | Costo/mes |
|---|---|
| Shopify | $1 (promo 3 meses), después $39 |
| VPS Hetzner | $4.5 |
| Claude Pro | $20 |
| AutoDS (después de trial 30 días) | ~$30-70 |
| SearchApi (cuando se agoten credits) | ~$50 |
| Meta Ads (variable) | $20-50/día |
| **Total mes 2-3** | ~$200-300/mes |

### Trial clock
- **AutoDS trial**: vence ~2026-12-23 (30 días desde 11-23). Quedan ~3 semanas.
- **Shopify promo**: $1/mes por 3 meses desde ~2026-11-27.
- **SearchApi**: ~60-75 credits restantes (verificar con /api/v1/me).

## 3. Estado actual (2026-12-01)

### ✅ Hecho y verificado
- Infra base: ngrok + n8n Docker + webhook Shopify → Supabase.
- Renovación token Shopify automática cada 20h.
- Research workflow hNwyHv5LQAJ8GVNq: 80% funcional, fixes aplicados (gemini-3.5-flash, clean() corregido, pipeline determinista, contador real).
- 3 filas del run 3 con source_url corregido vía SQL UPDATE.
- Jar Opener identificado como candidate: margin 78.9%, profit_after_ads $8.39, supplier AliExpress Choice 4.9★ con 1082 vendidos.
- GitHub como Single Source of Truth: PROJECT_STATUS.md + AGENTS.md + .gitignore sync.
- PayPal conectado a Shopify (USD, cuenta i.gadgetslove10@gmail.com).
- Branch chore/project-status-infra con todos los commits.

### ⏳ Pendiente inmediato
1. **Run 4** (~9 créditos) para validar fix de clean() en ejecución real. NO crítico — el Jar Opener ya tiene source_url corregido manualmente.
2. **Instalar agent-browser + yt-dlp** en laptop (prompt listo en PROMPT_INSTALL_3_CAPACIDADES.md).
3. **Instalar MoneyPrinterTurbo** (prompt listo en PROMPT_INSTALL_MONEYPRINTER.md).
4. **Listar Jar Opener en Shopify** manualmente (título + descripción + pricing ya preparados).
5. **Procesar 5 productos TikTok** para CSV del batch (esperando screenshots del usuario).
6. **Backup completo laptop** a disco externo (usuario en proceso).
7. **Migración VPS Hetzner** cuando consigas PC prestada o confirmes VPS.

### ❌ No hacer ahora
- NO construir Hermes, Arquitecto, Guardián (fase futura).
- NO pagar Higgsfield (usar MoneyPrinterTurbo gratis).
- NO pagar Z Code Pro ($56/mes) hasta mes 3+.
- NO abrir mercado EU/LatAm hasta tener revenue en US.
- NO crear LLC en US hasta $300+ profit acumulado.
- NO run 4 del research workflow hasta necesitar validación real (Jar Opener ya tiene datos).
- NO rotar secretos hasta tener backup completo y VPS migrado.

## 4. Jar Opener — plan de lanzamiento (listo para ejecutar)

### Datos del producto
- **Title**: Automatic Handheld Can and Jar Opener
- **AliExpress URL**: https://www.aliexpress.us/item/3256807619118033.html
- **Supplier**: AliExpress Choice, rating 4.9★, 1082 vendidos
- **Cost**: $6.33
- **Shipping**: free (AliExpress Standard Shipping)
- **Price Shopify**: $29.99
- **Compare at**: $49.99
- **Gross margin**: 78.9% / $23.66
- **Profit after ads**: $8.39 (CPA estimado $12)

### Shopify listing (pegar en admin)
- **Título SEO**: `One-Touch Electric Jar Opener — Effortless Bottle & Can Opener for Arthritis Relief`
- **Descripción**: (ver prompt anterior, incluye features, specs, shipping)
- **Inventory**: Track quantity ON, stock inicial 50 (conservador, NO 999)
- **Continue selling when out of stock**: OFF (evitar overselling)
- **Shipping**: Free shipping US
- **Images**: descargar de AliExpress supplier, marcar para reemplazo (licencia restrictiva)

### AutoDS settings (al importar el producto)
- **Maximum Loss**: 0 (safety net: frena si supplier sube precio)
- **Stock Monitoring**: ON
- **Price Monitoring**: ON

### Video content (5 hooks para TikTok)
1. "POV: tu abuela puede abrir frascos sola otra vez" — emocional, artritis
2. "Compré esto para mi mamá con artritis — casi llora" — emocional, family
3. "3 segundos. Eso es todo lo que tarda abrir cualquier frasco ahora" — demo rápida
4. "Dejá de pelearte con frascos. Esto de $30 cambió mi vida" — problem-solution
5. "Idea de regalo para padres ancianos que viven solos" — gift angle

### CPA max calculado (para Meta Ads cuando se lancen)
- profit_before_ads = $20.39
- CPA break-even = $20.39
- CPA target = $10-12 (deja $8-10 profit por venta)
- Si después de $30 gastados en un creative no hay ventas o CPA proyectado > $20, matar ese creative.

## 5. Herramientas decididas (NO cambiar sin autorización)

| Categoría | Herramienta | Costo | Alternativa considerada |
|---|---|---|---|
| Builder/IDE | Claude Code (Pro) | $20/mes | Z Code Pro ($56, futuro) |
| Cerebro estratégico | Z Code (desktop) | $0 (Lite) | — |
| Workflow engine | n8n (Docker) | $0 self-hosted | — |
| Database | Supabase | $0 (free tier) | — |
| Tienda | Shopify | $1/mes promo | — |
| Dropshipping | AutoDS | $0 (trial) → $30-70/mes | — |
| Research model | Gemini 3.5-flash | $0 (free tier) | Claude API (caro) |
| Search | SearchApi | ~$50/mes (cuando se agoten credits) | pytrends (gratis para Trends) |
| Video creation | MoneyPrinterTurbo | $0 (open-source) | Higgsfield ($25/mes, NO) |
| Voiceover | Voicebox | $0 (open-source) | ElevenLabs ($22/mes, NO) |
| Video high-quality | Google Flow | $0 (free tier Google) | — |
| Browser automation | agent-browser (Vercel) | $0 (open-source) | Playwright CLI |
| Video download | yt-dlp | $0 (open-source) | — |
| Pago | PayPal | ~4.9%+$0.30 por venta | Stripe (requiere LLC, futuro) |
| VPS | Hetzner CX22 | €4/mes | — |
| Dominio | Namecheap/Cloudflare | $12/año | — |

## 6. Discrepancias detectadas (resolver)

Z Code detectó 4 discrepancias entre PROJECT_STATUS.md y AGENTS.md. Resolución:

1. **Moneda de la tienda**: PROJECT_STATUS dice ARS, AGENTS.md dice USD. **Realidad: USD** (usuario la cambió el 2026-11-24). PROJECT_STATUS §2 y §6 necesitan actualización. Riesgo #7 (total_usd guarda ARS) ya no aplica.

2. **Créditos SearchApi**: 75 (bitácora 11-23) vs ~60 (AGENTS.md 11-24). **Resolver**: ejecutar consulta gratuita /api/v1/me vía workflow B4sFMVncptK3CbgL. Probablemente ~60 es correcto (consumo entre 11-23 y 11-24 no registrado en bitácora).

3. **.gitignore**: PROJECT_STATUS §6 riesgo 12 y §7 dicen que falta, pero commit 4f9386a lo añadió. **Realidad: ya existe**. PROJECT_STATUS necesita actualización para marcar como hecho.

4. **Fechas**: AGENTS.md congelado en 2026-11-24, bitácora va hasta 11-27, hoy es 12-01. AutoDS trial vence ~12-23. AGENTS.md necesita actualización de fecha y estado.

## 7. Roadmap próximos 30 días

### Semana 1 (1-7 dic): Setup y primer producto
- Instalar agent-browser + yt-dlp + MoneyPrinterTurbo.
- Listar Jar Opener en Shopify manualmente.
- Configurar AutoDS: Maximum Loss=0, Stock Monitoring ON.
- Generar 5-10 videos TikTok del Jar Opener con MoneyPrinterTurbo.
- Setup TikTok business account + link Shopify en bio.
- Postear 2-3 videos/día rotando hooks.
- Verificar créditos SearchApi reales.

### Semana 2 (8-14 dic): Validación
- Analizar tracción orgánica del Jar Opener (views, likes, clicks).
- Si tracciona: lanzar Meta Ads $20-30/día sobre el mejor video.
- Si no tracciona: probar otro ángulo/hooks antes de descartar.
- Procesar batch de 5-10 productos TikTok (con VLM + screenshots).
- Listar 2do producto en Shopify.

### Semana 3 (15-21 dic): Escalar o pivot
- Si Jar Opener vende: escalar ads, generar más videos, optimizar landing.
- Si no vende: descartar, lanzar 2do producto, repetir ciclo.
- Decidir sobre AutoDS: pagar o cancelar antes del vencimiento (12-23).

### Semana 4 (22-28 dic): Infraestructura
- Migrar n8n a VPS Hetzner (24/7 sin depender de laptop).
- Backup completo de laptop a disco externo.
- Rotar secretos expuestos (ngrok, Shopify, n8n API key).
- Merge branch chore/project-status-infra a main.
- Preparar fase 2: construir Listing Workflow (candidate → Shopify automático).

## 8. Reglas y acuerdos (no infringir)

1. **Monetización primero, infraestructura después.** El reloj de trials corre.
2. **Hermes es el único supervisor** cuando se construya (fase futura).
3. **Decisiones críticas requieren aprobación humana**: publicar productos, gastar dinero en ads, cambiar status a approved/published.
4. **No crear nodos Shopify ni AutoDS sin autorización** en los workflows.
5. **No rotar secretos sin autorización** y sin backup previo.
6. **GitHub es la fuente de verdad**. Cualquier AI que arranque sesión debe leer PROJECT_STATUS.md + AGENTS.md + este archivo primero.
7. **Siempre buscar solución vía skills/plugins/tools** antes de decir "no se puede" (orden detallado de búsqueda en §11).
8. **No sobreingeniar.** Si 3 productos se manejan manualmente, no construir Listing Workflow todavía.
9. **Cada agente se construye cuando el volumen de trabajo manual lo obligue**, no antes.
10. **El AI es el builder, no el runner.** El runner es n8n. El AI deja de ser necesario cuando el workflow está construido.

## 9. Prompts preparados (listos para ejecutar)

Archivos guardados en `/home/z/my-project/download/` (sandbox Z.ai) y pendientes de copiar al repo:

| Archivo | Para qué | Estado |
|---|---|---|
| PROMPT_INVESTIGADOR_PRODUCTOS.md | Prompt original del research agent | Histórico |
| PROMPT_AUTONOMO_ETAPA4.md | Ejecución autónoma Etapa 4 | Histórico |
| PROMPT_RUN4_FIXES_5_6.md | Fixes #5 y #6 del research workflow | Pendiente (NO crítico) |
| PROMPT_BATCH_30_TIKTOK.md | Batch de 30 productos TikTok | Pendiente (ejecutar cuando tengas 5 productos) |
| FUTURE_TASK_ZCODE_MIGRATION.md | Plan migración Z Code (mes 3+) | Referencia futura |
| PROMPT_INSTALL_MONEYPRINTER.md | Instalar MoneyPrinterTurbo | Pendiente |
| PROMPT_INSTALL_3_CAPACIDADES.md | Instalar agent-browser + yt-dlp + verificar visión | Pendiente |
| DROPP_STRATEGIC_CONTEXT.md | **Este archivo** | Nuevo |

**Acción**: copiar estos archivos a `C:\Users\ceehv\Desktop\HERRAMIENTAS\git-dropp\n8n-auto-dropp\download\` y commitearlos al repo para que Z Code y Claude Code tengan acceso.

## 10. Contacto y handoff

- **Z.ai web chat**: conversación estratégica, planning, research.
- **Z Code desktop**: continuación del proyecto, ejecución de tareas, análisis.
- **Claude Code (VS Code terminal)**: construcción técnica, workflows n8n, MCPs.
- **GitHub repo**: puente entre todos. Siempre sync.

Cuando cualquier AI (Claude, Z Code, Gemini, ChatGPT) arranque una sesión nueva, debe leer en este orden:
1. `PROJECT_STATUS.md` (estado técnico + bitácora)
2. `AGENTS.md` (stack + reglas)
3. `DROPP_STRATEGIC_CONTEXT.md` (este archivo — decisiones estratégicas y plan)

Así todas las herramientas están al mismo nivel sin necesidad de reexplicar el proyecto.

## 11. Regla expandida: siempre buscar solución vía tools/repos/skills

Antes de construir cualquier cosa desde cero, seguir este orden:

1. **¿Existe un MCP server?** Buscar en mcpservers.com, mcpmarket.com, o GitHub "MCP server for [herramienta]". Ej: "MCP server for n8n", "MCP server for Shopify". Si existe, instalarlo antes de construir integración custom.
2. **¿Existe una skill de Claude Code / Z Code?** Buscar en github.com/skills, skillsdirectory.com, o GitHub "claude code skill [tarea]". Ej: "claude code skill tiktok", "claude code skill shopify".
3. **¿Existe un workflow template de n8n?** Buscar en n8n.io/workflows antes de construir un workflow desde cero. Clonar y adaptar ahorra 80% del trabajo.
4. **¿Existe un repo de GitHub que resuelva el problema?** Buscar en GitHub "topic:[área]". Ej: "topic:dropshipping-automation", "topic:shopify-api". Clonar, adaptar, no construir desde cero.
5. **¿Existe una extensión de Chrome?** Para tareas de navegador (scraping, automation), buscar en Chrome Web Store antes de escribir código de automatización.
6. **¿Existe una herramienta open-source equivalente a una paga?** Antes de pagar cualquier suscripción, buscar alternativa gratuita en: GitHub (awesome-lists), alternativeto.net, r/selfhosted (Reddit). Ej: Higgsfield ($25/mes) → MoneyPrinterTurbo ($0), ElevenLabs ($22/mes) → Voicebox ($0).
7. **Clonar y adaptar vs construir desde cero.** Si un repo/workflow resuelve el 80% del problema, clonarlo y adaptar el 20% restante. No reinventar la rueda. Ahorra tokens, tiempo, y bugs.
8. **Si nada existe, combinar skills existentes para construir la solución.** Ej: agent-browser + VLM + WebSearch = solución para identificar productos de TikTok desde un URL.

**Regla de oro:** cada vez que aparezca una "piedra en el camino", el AI debe buscar en este orden antes de decir "no se puede" o "hay que construirlo desde cero". El usuario encontró muchas soluciones en TikTok (ej: Higgsfield → MoneyPrinterTurbo) y espera que el AI haga lo mismo de forma proactiva.

---

*Última actualización: 2026-12-01 por Z.ai web chat (sesión web-12a6e453). §11 añadida por Z Code desktop el 2026-12-01.*
*Próxima actualización: cuando se complete el setup de semana 1 o haya cambios estratégicos.*
