"""Configuración del prospector. Todo lo secreto viene de variables de entorno
(Vercel -> Settings -> Environment Variables, o un archivo .env local que NO se sube)."""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load_dotenv():
    f = ROOT / ".env"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()


def env(key, default=""):
    return (os.environ.get(key) or os.environ.get(key.lower()) or default).strip()  # también en minúscula


# --- Supabase (misma base que el sitio) ---
SUPABASE_URL = env("SUPABASE_URL").rstrip("/")
SUPABASE_PUBLIC_KEY = env("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = env("SUPABASE_SERVICE_ROLE_KEY") or env("SUPABASE_SECRET_KEY")

# --- Acceso ---
PANEL_PIN = env("PANEL_PIN")
SESSION_SECRET = env("SESSION_SECRET")
CRON_SECRET = env("CRON_SECRET")
REPO = "/".join(x for x in (env("VERCEL_GIT_REPO_OWNER"), env("VERCEL_GIT_REPO_SLUG")) if x)  # Vercel los completa solo
PIN_MAX_TRIES = 3           # por dispositivo
PIN_WINDOW_H = 4            # horas
PIN_IP_MAX_TRIES = 10       # respaldo anti-bypass (alguien que borra el id del dispositivo)
SESSION_HOURS = 12

# --- IA / fuentes ---
def _groq_keys():
    """GROQ_API_KEY, GROQ_API_KEY_2, GROQ_API_KEY_3... (también en minúscula). Se rotan al llegar al límite."""
    found = []
    for k, v in os.environ.items():
        m = re.match(r"^groq_api_key(?:_(\d+))?$", k, re.I)
        if m and v.strip():
            found.append((int(m.group(1) or 1), v.strip()))
    keys = []
    # La 2 va primero (la principal); la 1 y las demás quedan de respaldo.
    for _, v in sorted(found, key=lambda x: (0 if x[0] == 2 else 1, x[0])):
        if v not in keys:
            keys.append(v)
    return keys


GROQ_API_KEYS = _groq_keys()
# Todos los secretos juntos, para taparlos si alguno se cuela en un mensaje de error o en el diario
CLAVES = sorted({x for k, v in os.environ.items() if re.search(r"KEY|SECRET|PASS|TOKEN|_PIN$", k, re.I) for x in (v.strip(), v.replace(" ", "")) if len(x) >= 8 and x != SUPABASE_PUBLIC_KEY}, key=len, reverse=True)
GROQ_API_KEY = GROQ_API_KEYS[0] if GROQ_API_KEYS else ""
GROQ_MODELS = [m.strip() for m in env("GROQ_MODELS", "openai/gpt-oss-120b,openai/gpt-oss-20b,qwen/qwen3.8-27b").split(",") if m.strip()]
GOOGLE_MAPS_API_KEY = env("GOOGLE_MAPS_API_KEY")
GOOGLE_TOPE_MES = int(env("GOOGLE_TOPE_MES", "900") or 0)  # pedidos por mes de cada tipo; el límite gratis de Google es 1000
BRAVE_SEARCH_API_KEY = env("BRAVE_SEARCH_API_KEY")   # búsqueda web (pide tarjeta)
SERPER_API_KEY = env("SERPER_API_KEY")               # búsqueda web: 2500 gratis, sin tarjeta

# --- Mail (opcional) ---
SMTP_HOST = env("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(env("SMTP_PORT", "465") or 465)
SMTP_USER = env("SMTP_USER")
SMTP_PASS = env("SMTP_PASS").replace(" ", "")
IMAP_HOST = env("IMAP_HOST", "imap.gmail.com")

TELEGRAM_BOT_TOKEN = env("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = env("TELEGRAM_CHAT_ID")

TZ_OFFSET_H = -3  # Argentina

BOT_NOMBRE = env("BOT_NOMBRE", "")  # cómo se llama el bot en el panel; vacío = "el bot". Nunca aparece en los mails


# Quién puede preguntarle al bot desde el resto del panel (además de quien entró con el PIN): el mail con el que se inicia sesión en Supabase
PANEL_ADMIN = [x.strip().lower() for x in env("PANEL_ADMIN", "").split(",") if x.strip()]
# Lo que el bot sabe del resto del panel (api/_lib/ayuda.py tiene lo de Prospección). [clave] = pestaña a la que puede llevar
GUIA_PANEL = ""


def con_nombre(text):
    """"El bot está dormido" -> "EBoti está dormido"."""
    if not BOT_NOMBRE:
        return text
    for a, b in ((r"\bdel bot\b", "de " + BOT_NOMBRE), (r"\bal bot\b", "a " + BOT_NOMBRE), (r"\b[Ee]l bot\b", BOT_NOMBRE)):
        text = re.sub(a, b, text)
    return text


# Valores por defecto de la configuración editable desde el panel (tabla pr_settings).
# --- A quién buscar: ejemplo. Cambialo por los rubros que te compran; también se pueden sumar desde Buscar.
# "búsqueda | Provincia" = solo ahí; sin barra va rotando por todo el país.
# "productos" son líneas de tu catálogo (categoría o subcategoría), de la más a la menos indicada.
RUBROS = [
    {"rubro": "Carnicerías y frigoríficos", "productos": ["Gastronomía"], "buscar": [
        "cadena de carnicerías", "frigorífico venta mayorista", "fábrica de embutidos artesanales", "distribuidor gastronómico mercado central | Buenos Aires"]},
    {"rubro": "Bazares gastronómicos", "productos": ["Gastronomía"], "buscar": ["bazar gastronómico", "equipamiento para restaurantes y hoteles"]},
    {"rubro": "Ferreterías", "productos": ["Herramientas"], "buscar": ["ferretería mayorista", "distribuidora de herramientas"]},
]
# --- Los textos de los mails, por línea de tu catálogo (subcategoría). Escritos a mano: la IA solo decide a quién, con qué y qué nombrar de ellos.
# giro: cómo se presentan · hace: qué hace la línea · modelos: qué hay · vende: se agrega cuando la empresa revende · segun: producto a mostrar según lo que hacen ellos
LINEAS = {
    "Clipeadoras": {"que": "clipeadoras", "giro": "distribuidores de maquinaria e insumos para la industria alimenticia", "modelos": "Contamos también con los clips correspondientes.",
        "hace": ["Las clipeadoras cierran embutidos, bolsas y redes con un clip metálico, en reemplazo del atado manual con hilo."], "vende": "Al tratarse de un equipo que utiliza clips, el cliente que lo incorpora luego repone el insumo."},
}
GIRO = "distribuidores de herramientas e insumos industriales"  # para las líneas que no están arriba

# --- Cómo se muestra cada producto en los mails: {id: ("nombre", "qué hace")}. Los que no están acá los redacta la IA una vez.
FICHAS = {}


# --- Sentido común del filtro: casos ya resueltos que la IA usa de vara. Los que corregís desde el panel se suman solos.
CASOS = [
    ("Distribuidora para carnicerías que ya vende embutidoras, picadoras y clipeadoras", "compite", "ya vende las mismas máquinas"),
    ("Fábrica de chacinados: salames, jamones y chorizos propios", "si", "las usaría todos los días"),
    ("Vende tripas y especias para embutidos, sin máquinas", "si", "se las revendería a sus clientes"),
    ("Mayorista de bebidas y almacén", "no", "no procesa nada ni les vende a los que procesan"),
    ("Portal, revista, cámara empresaria o blog del rubro", "no", "no compra máquinas"),
]
DESTACADOS = [2, 5, 6, 7, 9]  # ids de tu catálogo: uno por línea, para que la IA elija con qué escribirle a cada uno

# --- Competencia: tus líneas que delatan a otro vendedor de lo mismo, y cómo reconocerlas en su web.
COMPITE = {"clipeadora": r"clip(?:p?e)?adoras?\b", "embutidora": r"embutidoras?\b", "picadora de carne": r"picadoras?\b", "pistola de impacto": r"(?:pistolas?|llaves?) (?:de )?impacto", "compresor de aire": r"compresor(?:es)? de aire"}
COMPITE_NUCLEO = ("clipeadora",)  # con una sola de estas ya alcanza


DEFAULT_SETTINGS = {
    "negocio": {
        "nombre": "Mi Empresa",
        "web": "https://www.miempresa.com.ar",
        "whatsapp": "5491100000000",
        "descripcion": ("Contá qué vendés, a quién y por qué te eligen. Ej: distribuidores de insumos industriales "
                        "con envíos a todo el país y precios mayoristas."),
        "firma": "Equipo Mi Empresa\nwww.miempresa.com.ar",
        "remitente": "Mi Empresa",
        "tono": "cercano y profesional, español rioplatense (vos)",
        "logo": "",
        "color": "#F47B20",
    },
    "links": {
        # {web} {lead} {campania} {id} {url} {productos} {texto} {whatsapp}
        "inicio": "{web}/?m={lead}&c={campania}",
        "producto": "{url}",                       # si no lleva {lead} se le agregan ?m= y &c= solos
        "whatsapp": "{web}/?m={lead}&c={campania}&wa=1&wp={productos}&wt={texto}",  # requiere js/prospector-tracker.js en tu web
    },
    "busqueda": {
        "objetivo": "Mayoristas y distribuidores que puedan usar o revender nuestros productos",
        "max_por_consulta": 40,
        "fuentes": ["google", "osm"],
    },
    "recoleccion": {
        "activo": True,
        "objetivo": "Mayoristas y distribuidores que puedan usar o revender nuestros productos",
        "consultas": [],            # se completan desde Buscar → "Usar para la recolección automática"
        "palabras": [],
        "zonas": [],
        "fuentes": ["google", "web", "datos", "osm"],
        "por_ciclo": 3,
        "max_por_busqueda": 20,
        "agenda_score": 60,
    },
    "envio": {
        "activo": False,
        "modo": "aprobar",
        "score_minimo": 60,
        "max_por_dia": 25,
        "hora_desde": 9,
        "hora_hasta": 18,
        "dias": [0, 1, 2, 3, 4],
        "seguimiento_dias": 5,
        "campania": "prospeccion",
        "exigencia": "exigente",    # filtro antes de escribirle a alguien: normal | exigente | muy_exigente
        "estilo": "diseno",         # diseno = logo, fotos y botones | personal = solo texto corto
        "adjuntar_fotos": True,
        "productos_por_mail": 1,      # con uno se parece más a un mail escrito a mano que a una publicidad
    },
}
