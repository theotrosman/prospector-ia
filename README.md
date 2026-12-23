# Prospector IA

**Encontrá clientes B2B por rubro, analizalos con IA y contactalos, todo desde un panel.**

Escribís qué tipo de cliente buscás ("mayoristas de insumos para frigoríficos en Santa Fe") y la app:
busca empresas en Google Maps, en la web, en datos abiertos del Estado y en directorios de cámaras.
Después lee la web de cada una y la IA decide si es un cliente potencial o competencia, le pone un puntaje
y elige qué productos de tu catálogo le servirían. Los mejores candidatos quedan en una **agenda tipo
tarjetero**, con botones para escribirles por WhatsApp, llamarlos o mandarles un mail personalizado.
Después medís quién entró a tu web desde ese mail y quién te consultó.

Corre gratis en **Vercel + Supabase + Groq**. El backend es Python sin dependencias.

![Agenda de clientes](docs/agenda.jpg)

## Qué hace

| | |
|---|---|
| **Agenda de clientes** | Una tarjeta por empresa, y el color dice en qué anda: verde (nueva), plateada (ya le escribimos), dorada (respondió) y negra (cliente). Se dan vuelta para ver lo último que pasó, se destacan con una estrella y se filtran por rubro, provincia, producto, puntaje y datos de contacto. |
| **Búsqueda multi‑fuente** | fichas de Google Maps ciudad por ciudad (con Serper, gratis y sin tarjeta, o con Places API), búsqueda web (Brave o Serper), **datos.gob.ar** (listados públicos de establecimientos), OpenStreetMap, páginas de cámaras y directorios leídas con IA, e importación de CSV/Excel (Claves, BDAR, Index, etc.). Respeta `robots.txt`. |
| **Contactos que faltan** | Si de una empresa solo se sabe el nombre y la ciudad, busca su ficha de Google, su web y lo que tenga publicado para conseguir mail y teléfono. Ante la duda de si es la misma empresa, no guarda nada. |
| **Análisis con IA** | Por cada empresa: cliente / competidor / descartar, puntaje 0‑100, rubro, por qué la eligió, qué productos le mandaría y el gancho comercial. |
| **Trabaja solo** | Con la campaña prendida busca empresas según cuántas le quedan, escribe, controla cada mail con una segunda IA (si no pasa lo rehace o lo descarta), lo manda a una hora sorteada y hace el seguimiento. El reloj es de Vercel (`crons` en `vercel.json`, entra en el plan gratis) y GitHub Actions queda de respaldo. |
| **Mails personalizados** | Texto escrito por la IA para cada empresa, con fotos de los productos adjuntas, links a tu web y un botón de WhatsApp con el mensaje ya escrito. Los revisás y aprobás vos, o dejás que lo haga el bot. |
| **Envío automático** | Arranca apagado. Tiene tope diario, intervalo entre mails, horario, días, seguimiento a los N días y modo "solo lo que apruebo". Detecta respuestas y pedidos de BAJA leyendo la bandeja de entrada (IMAP). |
| **Registro verificable** | Todo lo que pasó con cada empresa, en orden: mails, respuestas, rebotes, visitas a la web, WhatsApp y llamadas. La IA anota qué se dijo, qué pidieron y qué sigue, y al lado queda el texto original. Cada renglón lleva una huella encadenada con la anterior, así que se nota si algo se cambió o se borró, y *Verificar* compara los mails con la carpeta Enviados. Incluye embudo, qué funciona mejor y descarga en planilla. |
| **Rubros** | Una lista de rubros con sus búsquedas y los productos que mejor le van a cada uno (`RUBROS` en `api/_lib/config.py`). Se prenden, se apagan o se suman desde el panel escribiendo una idea suelta. |
| **Filtro con sentido común** | Antes de escribir, dos IAs distintas juzgan por separado a cada empresa con puntajes (¿vende lo mismo?, ¿es un proveedor más grande?, ¿lo usaría?, ¿lo revendería?, ¿tiene sentido escribirle?) y tienen que citar la frase que lo prueba. Si la cita no existe en los datos, no vale. También busca adentro del sitio de la empresa si vende tus mismas líneas. Los umbrales están en el código y se regula en Ajustes (*normal / exigente / muy exigente*). Si se equivoca lo corregís con un botón y usa ese caso como ejemplo. |
| **WhatsApp del día** | Las empresas con celular y sin mail publicado aparecen en su propia pestaña, ya filtradas y con el mensaje escrito. Se abre WhatsApp con un toque y queda anotado en el registro. No se mandan solos a propósito: un número que escribe automáticamente a desconocidos termina bloqueado. |
| **Todo sincronizado** | Cada mail, WhatsApp, llamada, respuesta o visita a la web se anota solo en las notas del contacto, y el mismo tilde se ve en la Agenda, la ficha, Empresas y WhatsApp. Si contactás a alguien a mano o lo descartás, el bot frena los mails que tenía preparados para esa empresa. |
| **Tarjetas que cuentan algo** | El color dice en qué punto está cada contacto: verde (nueva), plateada (ya le escribiste), dorada (respondió) y negra (te compró). Se dan vuelta y muestran la última nota y qué sigue. |
| **Buscar en las notas** | "compró embutidora", "respondieron" o "interesados" traen las tarjetas que corresponden, y cada una muestra por qué apareció. No gasta IA. |
| **Carpetas** | Cada tarjeta se arrastra a una carpeta o se guarda con un toque. |
| **Un ayudante al que se le pregunta** | En todas las pantallas. Contesta cómo se usa algo, a quién conviene escribirle o qué significan los números, mirando lo que tenés en pantalla y tus datos, y te lleva al lugar. Los teléfonos y mails se tapan antes de mandar la pregunta a la IA. Sin cupo de IA contesta con el manual. |
| **Competencia** | Lista de competidores detectados y un informe de la IA: quiénes son los más fuertes, dónde están flojos, qué zonas tienen menos competencia y acciones para la semana. |
| **Simulador** | Probás la IA con empresas ficticias e intereses concretos, generás variantes de mail, mandás pruebas a tu casilla, analizás una web real o armás la respuesta a un cliente. |
| **Estadísticas** | Clicks desde cada mail, productos que vieron, consultas por WhatsApp por empresa y por producto, respuestas y bajas. Filtra bots y escáneres de mail. |
| **Acceso con PIN** | 3 intentos cada 4 horas por dispositivo. La interfaz se entrega recién después del PIN y el PIN vive solo en una variable de entorno. |

<p>
  <img src="docs/agenda-detalle.jpg" width="49%" alt="Tarjeta abierta con la nota de la IA y los productos sugeridos">
  <img src="docs/simulador.jpg" width="49%" alt="Simulador de mails">
</p>

## Cómo funciona

```
Navegador (index.html + PIN)  ──►  /api/prospector  (Vercel, Python stdlib)
                                     │
            ┌────────────────────────┼─────────────────────────┐
            ▼                        ▼                         ▼
   Fuentes públicas            Groq (IA)                  Supabase
   Maps · web · datos.gob.ar   análisis · mails ·         empresas · mails · cola
   OSM · cámaras · webs        informe · simulador        de tareas · ajustes · clicks
            ▲
   Vercel Cron (+ GitHub Actions) ── busca, escribe y manda solo

Tu sitio web + js/prospector-tracker.js ──► analytics_events (clicks de los mails)
```

- **Cola de tareas:** Vercel corta cada función a los 60 s, así que buscar y analizar se parte en
  tareas chicas. Las procesa el navegador mientras tenés el panel abierto y la Action cuando está cerrado.
- **Groq:** rota entre modelos y claves (`GROQ_API_KEY_2` primero y `GROQ_API_KEY` de respaldo) cuando
  alguno llega a su límite de tokens por minuto.
- **Sin Supabase** usa SQLite local, para probarlo en tu compu sin configurar nada.

## Instalación (10 minutos)

1. **Usá este template** (botón *Use this template*) y conectá el repo nuevo a **Vercel**.
2. **Supabase:** creá un proyecto y corré `supabase/schema.sql` en el SQL Editor.
3. **Variables en Vercel** (ver `.env.example`). Las mínimas son `PANEL_PIN`, `SESSION_SECRET`,
   `GROQ_API_KEY`, `SUPABASE_URL` y `SUPABASE_SERVICE_ROLE_KEY`. Las opcionales: `GOOGLE_MAPS_API_KEY`,
   `BRAVE_SEARCH_API_KEY`, `SMTP_USER` y `SMTP_PASS`, Telegram.
4. **Tu catálogo:** editá `catalogo.csv`, o usá `CATALOGO_URL`, o la tabla `pr_productos`.
5. **Tu web:** pegá `js/prospector-tracker.js` en tu sitio para medir los clicks de los mails
   (las instrucciones están en el archivo).
6. **Que trabaje solo:** cargá `CRON_SECRET` en Vercel y volvé a desplegar; con eso alcanza. De respaldo, en GitHub → Settings → Secrets and variables → Actions, creá el secret
   `CRON_SECRET` (con el mismo valor que en Vercel) y la variable `PROSPECTOR_URL`
   (`https://tu-proyecto.vercel.app/api/prospector?a=cron`).
7. Entrá, poné el PIN y configurá tu negocio en **Ajustes**.

### Probar en tu compu

```bash
cp .env.example .env   # completá PANEL_PIN y GROQ_API_KEY
python3 scripts/dev_server.py
```

Abrí `http://localhost:8787`.

## Uso responsable

- Solo se usan fuentes públicas y APIs oficiales. Las páginas se leen si su `robots.txt` lo permite.
  Las bases pagas se importan con el archivo que ya tenés.
- Los mails son B2B, a direcciones comerciales publicadas por las empresas. Cada mail incluye la
  opción de darse de baja (responder BAJA), y la baja se respeta sola.
- El envío automático viene apagado y tiene límites, para no saturar ni caer en spam.

## Stack

Python 3 (solo librería estándar) · Vercel Functions · Supabase (Postgres + PostgREST) · Groq
(`gpt-oss-120b`, `gpt-oss-20b`, `qwen3`) · HTML/CSS/JS sin frameworks · GitHub Actions.

## Licencia

MIT.
