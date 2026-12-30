"""Ajoute des articles à la revue de presse. Usage : python3 ajoute-presse.py articles.json
articles.json : [{"media":"DNA","titre":"...","url":"https://...","langue":"fr","site":true si l'article parle du site}], du plus récent au plus ancien."""
import re, json, html, sys, datetime
from urllib.parse import urlsplit
def rd(f): return open(f, encoding="utf-8").read()
def wr(f, s): open(f, "w", encoding="utf-8").write(s)
def cle(u): p = urlsplit(u); return p.netloc.replace("www.", "") + p.path.rstrip("/")
e = lambda t: html.escape(t, quote=True)
p = rd("presse.html")
deja = {cle(html.unescape(u)) for u in re.findall(r'class="art" href="([^"]+)"', p)}
neufs = []
for a in json.load(open(sys.argv[1], encoding="utf-8")):
    assert a["url"].startswith("https://") and a["langue"] in ("fr", "de") and a["titre"] and a["media"]
    if cle(a["url"]) not in deja: deja.add(cle(a["url"])); neufs.append(a)
if not neufs: print("Rien de nouveau"); sys.exit()
fl = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7M7 7h10v10"/></svg>'
carte = lambda a: ('<a class="art" href="%s" target="_blank" rel="noopener" data-l="%s" data-m="%s"%s><div class="art-top"><span class="ml">%s</span><span class="lg">%s</span></div><h2>%s</h2><div class="art-ft"><span>%s</span>%s</div></a>' % (e(a["url"]), a["langue"], e(a["media"]), ' data-s="1"' if a.get("site") else "", e(a["media"]), a["langue"].upper(), e(a["titre"]), urlsplit(a["url"]).netloc.replace("www.", ""), fl))
for bloc, vrai in (('id="gs"', True), ('id="g">', False)):
    c = "".join(carte(a) for a in neufs if bool(a.get("site")) == vrai)
    k = p.index(">", p.index(bloc)) + 1
    p = p[:k] + c + p[k:]
def ld(m):
    d = json.loads(m[2]); l = d["mainEntity"]["itemListElement"]
    l[:0] = [{"@type": "ListItem", "item": {"@type": "NewsArticle", "headline": a["titre"], "url": a["url"], "inLanguage": a["langue"], "publisher": {"@type": "Organization", "name": a["media"]}}} for a in neufs]
    for i, x in enumerate(l): x["position"] = i + 1
    return m[1] + json.dumps(d, ensure_ascii=False) + m[3]
p = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, p, count=1, flags=re.S)
arts = re.findall(r'data-l="(\w\w)" data-m="([^"]+)"', p); n = len(arts); med = sorted({m for _, m in arts}, key=lambda x: html.unescape(x).lower())
fr = sum(l == "fr" for l, _ in arts)
p = re.sub(r'(<option value="">Tous les médias</option>).*?</select>', lambda m: m[1] + "".join('<option value="%s">%s</option>' % (x, x) for x in med) + "</select>", p, count=1, flags=re.S)
p = re.sub(r'<div class="stats">.*?</div>', '<div class="stats"><span><b>%d</b> articles</span><span><b>%d</b> médias</span><span>🇫🇷 <b>%d</b> en français</span><span>🇩🇪 <b>%d</b> en allemand</span></div>' % (n, len(med), fr, n - fr), p, count=1, flags=re.S)
wr("presse.html", p)
i = rd("index.html"); i = re.sub(r'\b\d+ articles(, France et Allemagne| FR / DE)', lambda m: "%d articles%s" % (n, m[1]), i); wr("index.html", i)
j = datetime.date.today().isoformat(); s = rd("sitemap.xml")
s = re.sub(r'(<loc>https://luka\.gaugein\.fr/(?:presse\.html)?</loc><lastmod>)[^<]*', lambda m: m[1] + j, s); wr("sitemap.xml", s)
print(len(neufs), "ajouté(s), total", n)
