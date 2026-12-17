#!/usr/bin/env python3
"""Preenche/atualiza os canais de novos_canais.json direto do YouTube (yt-dlp) e regenera o .js da TV90.
Reexecutar = ressincronizar: o canal e refeito com o que existe hoje no YouTube.   pip install yt-dlp
Filtros (tv90_filtros.py): só pt-BR, só episódios/partes, sem canais que falam sobre os programas."""
import importlib.util, json, re, sys
from collections import Counter
from pathlib import Path
import yt_dlp
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import tv90_filtros as flt
spec = importlib.util.spec_from_file_location("conv", AQUI / "tv90-convert.py"); conv = importlib.util.module_from_spec(spec); spec.loader.exec_module(conv)
cfg = json.loads((AQUI / "novos_canais.json").read_text(encoding="utf-8"))
JSON_P, JS_P = AQUI / "tv90_lista_completa.json", AQUI / "tv90_lista_completa.js"
data = json.loads(JSON_P.read_text(encoding="utf-8"))
ydl = yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "skip_download": True, "ignoreerrors": True})
def coletar(url, prof=0):
    """Entradas de vídeo de uma URL; playlists encontradas dentro (ex.: aba Playlists de um canal) são expandidas."""
    info = ydl.extract_info(url, download=False) or {}
    for e in info.get("entries") or ([info] if info.get("id") else []):
        if not e: continue
        eu = e.get("url") or e.get("webpage_url") or ""
        if prof < 2 and eu and (e.get("_type") == "playlist" or "/playlist?" in eu):
            yield from coletar(eu, prof + 1)
        else:
            yield e
def mmss(s): s = int(s); return f"{s//3600}:{s%3600//60:02d}:{s%60:02d}" if s >= 3600 else f"{s//60}:{s%60:02d}"
oficiais = {flt.norm(x) for x in cfg.get("canais_oficiais", [])}
exigir = cfg.get("exigir_marca_pt", True)
max_ep = cfg.get("max_episodio_s")  # None = sem limite (compilações passam)
for c in cfg["canais"]:
    vids, vistos = [], set()
    assunto = flt.assunto_regex(c["canal"], c["fontes"])
    for f in c["fontes"]:
        ents = list(coletar(f["url"]))
        n, cortes = 0, Counter()
        for e in ents:
            if not e or not e.get("id") or e["id"] in vistos or len(e["id"]) != 11: continue
            d = e.get("duration")
            if not d or d < f.get("min", cfg.get("min_duracao_s", 240)): continue
            if f.get("maxd") and d > f["maxd"]: continue
            if f.get("anos"):  # ex.: [1990, 2001] — descarta títulos que citam só anos fora da faixa
                ys = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", e.get("title") or "")]
                if ys and not any(f["anos"][0] <= y <= f["anos"][1] for y in ys): continue
            if f.get("contem") and not f.get("sem_filtros") and not any(flt.norm(k) in flt.norm(e.get("title")) for k in f["contem"]): continue
            canal_up = e.get("channel") or e.get("uploader") or ""
            m = None if f.get("sem_filtros") else flt.motivo(e.get("title"), canal_up, d, e.get("language"), assunto, oficiais, exigir, max_ep, bool(f.get("intervalo")))
            if m: cortes[m] += 1; continue
            if n >= f.get("max", cfg.get("max_por_fonte", 40)): break
            vistos.add(e["id"]); n += 1
            up = e.get("upload_date") or ""
            vids.append({"id": e["id"], "title": e.get("title") or "", "duration": int(d), "duration_string": mmss(d),
                "upload_date": up, "upload_date_iso": f"{up[:4]}-{up[4:6]}-{up[6:]}" if len(up) == 8 else "",
                "channel": canal_up, "channel_id": e.get("channel_id") or "",
                "url": f"https://www.youtube.com/watch?v={e['id']}", "dia": "TODOS", "horarios": ["MANHA", "TARDE", "NOITE"],
                "kids": f.get("kids", not f.get("intervalo")), "playlist": "yes", **({"intervalo": True} if f.get("intervalo") else {}),
                "show_name": f["show_name"], "tv90_channel": c["canal"], "tv90_channel_number": c["numero"]})
        print(f"  {c['canal']} / {f['show_name']}: {n} videos" + (f"  (descartados: {dict(cortes)})" if cortes else ""))
    data["channels"] = [x for x in data["channels"] if x.get("canal") != c["canal"]]
    if vids: data["channels"].append({"canal": c["canal"], "numero": c["numero"], "videos": vids})
    else: print(f"  AVISO: {c['canal']} ficou sem videos (confira as fontes).")
allv = [v for x in data["channels"] for v in x["videos"]]
data["total_videos"], data["unique_video_ids"] = len(allv), len({v["id"] for v in allv})
JSON_P.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
conv._write_javascript_bundle(JSON_P, JS_P)
print("Pronto. Recarregue a TV90 (no celular, feche e reabra o app para atualizar o cache).")
