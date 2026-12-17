"""Filtros do tv90-add-channels.py: só pt-BR, só episódios e comerciais (compilações ou não), sem canais *sobre* os programas."""
import re, unicodedata

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

# sinais de outro idioma (espanhol, inglês, português de Portugal) ou de áudio original legendado
RUIM_IDIOMA = re.compile(r"\b(latino|latina|espanol|castellano|doblaje|doblad[oa]s?|capitulo|subtitulad[oa]|english|episodes?|dubbed|subbed|legendad[oa]s?|dobragem|pt-?pt|portugal)\b")
# sinais de português brasileiro
PT_BR = re.compile(r"\b(dublad[oa]s?|dublagem|portugues|pt-?br|brasil|brasileir[oa]s?|episodio|temporada|parte|completo|intervalos?|comerciais?|comercial)\b")
# conversa sobre o programa (vale para episódios e para comerciais)
CONVERSA = r"#shorts|\b(reacao|reagindo|react|analise|review|resenha|teoria|explicad[oa]|abertura|encerramento|entrevista|bastidores|making of|shorts?)\b"
# no catálogo de episódios, também saem estes (não são episódio)
SO_EPISODIO = r"\b(curiosidades?|resumo|relembr\w*|nostalgia|top\s*\d+|ranking|melhores|dubladores|comparacao|vs|promo|chamada|vinheta|trailer|cenas|momentos|clipe|amv|parodia|gameplay|unboxing|documentario|o que aconteceu|voce lembra)\b"
NAO_COMERCIAL, NAO_EPISODIO = re.compile(CONVERSA), re.compile(CONVERSA + "|" + SO_EPISODIO)
FAN = r"fas?|fans?|fanclube|nostalgi\w*|retro|memori\w*|saudade|saudosismo|arquivos?|archive|infancia|anos\s*(?:80|90|2000)"

def motivo(titulo, canal_upload, duracao, lang, assunto_re, oficiais, exigir_marca, max_ep_s, e_intervalo):
    """None se o vídeo passa; senão 'idioma', 'canal' ou 'nao_episodio'. Compilações passam (max_ep_s=None)."""
    t = norm(titulo)
    if lang and not str(lang).lower().startswith("pt"): return "idioma"
    if str(lang or "").lower() == "pt-pt": return "idioma"
    if RUIM_IDIOMA.search(t): return "idioma"
    if exigir_marca and not PT_BR.search(t): return "idioma"
    if e_intervalo:  # comerciais vêm de canais de arquivo: sem filtro de canal
        return "nao_episodio" if NAO_COMERCIAL.search(t) else None
    c = norm(canal_upload)
    if c not in oficiais and (assunto_re.search(c) or re.search(r"\b(?:%s)\b" % FAN, c)): return "canal"
    if NAO_EPISODIO.search(t) or (max_ep_s and duracao and duracao > max_ep_s): return "nao_episodio"
    return None

def assunto_regex(nome_canal, fontes):
    palavras = {"cartoon", "cartoon network", "fox kids", "jetix", norm(nome_canal)}
    for f in fontes:
        if f.get("intervalo") or f.get("sem_filtros"): continue
        palavras.add(norm(f["show_name"]))
        palavras.update(norm(k) for k in f.get("contem", []))
    palavras = sorted((p for p in palavras if len(p) >= 3), key=len, reverse=True)
    return re.compile(r"\b(?:%s)\b" % "|".join(re.escape(p) for p in palavras))
