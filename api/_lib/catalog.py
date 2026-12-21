"""Catálogo propio: lo que la IA puede recomendar. Se lee de (en este orden):
  1. CATALOGO_URL  -> URL a un .json (lista) o .csv
  2. catalogo.csv  -> archivo en la raíz del repo
  3. Supabase      -> tabla pr_productos (ver supabase/schema.sql)
Columnas: id, nombre, url, imagen, categoria, subcategoria, descripcion, disponible
"""
import csv
import io
import json
import re
import time

from . import http, store
from .config import ROOT, env

_cache = {"t": 0, "data": []}
TTL = 300


def _clean(text, n=220):
    t = re.sub(r"<[^>]+>", " ", str(text or ""))
    return re.sub(r"\s+", " ", t).strip()[:n]


def _norm(rows):
    out = []
    for i, r in enumerate(rows, 1):
        g = {str(k).strip().lower(): (v.strip() if isinstance(v, str) else v) for k, v in r.items() if k}
        name = g.get("nombre") or g.get("name") or g.get("producto")
        if not name:
            continue
        disp = str(g.get("disponible", "si")).strip().lower()
        out.append({
            "id": g.get("id") or i, "name": name, "url": g.get("url") or g.get("link") or "",
            "img": g.get("imagen") or g.get("img") or g.get("image") or "", "images": [],
            "categoria": g.get("categoria") or g.get("category") or "", "subcategoria": g.get("subcategoria") or "",
            "short": _clean(g.get("descripcion") or g.get("short") or g.get("description") or "", 160),
            "disponible": disp not in ("no", "0", "false", "sin stock"),
        })
    return out


def _load():
    url = env("CATALOGO_URL")
    if url:
        r = http.get(url, timeout=25)
        if r.status >= 300:
            raise RuntimeError("Catálogo: %s respondió %s" % (url, r.status))
        if url.lower().split("?")[0].endswith(".csv"):
            return _norm(list(csv.DictReader(io.StringIO(r.text))))
        return _norm(r.json())
    f = ROOT / "catalogo.csv"
    if f.exists():
        with f.open(encoding="utf-8-sig", newline="") as fh:
            return _norm(list(csv.DictReader(fh)))
    if store.mode() == "supabase":
        return _norm(store.select("pr_productos", order="id", limit=2000))
    return []


def products(force=False):
    if not force and _cache["data"] and time.time() - _cache["t"] < TTL:
        return _cache["data"]
    try:
        data = _load()
    except Exception:
        data = _cache["data"]
    _cache.update(t=time.time(), data=data)
    return data


def by_ids(ids):
    idx = {str(p["id"]): p for p in products()}
    return [idx[str(i)] for i in ids or [] if str(i) in idx]


def compact_for_ai(limit=400):
    groups = {}
    for p in products()[:limit]:
        key = p["subcategoria"] or p["categoria"] or "Otros"
        name = p["name"] if len(p["name"]) <= 36 else p["name"][:34].rstrip() + "…"
        groups.setdefault(key, []).append("%s %s%s" % (p["id"], name, "" if p["disponible"] else " (sin stock)"))
    return "\n".join("%s: %s" % (k, "; ".join(v)) for k, v in groups.items())
