import re, json, html, datetime, urllib.request

URL = "https://www.onparticipe.fr/c/hTDDyFNY"

def montant(page):
    texte = html.unescape(re.sub(r"<[^>]+>", " ", page))
    m = re.search(r"(\d{1,3}(?:[ \u00a0\u202f.]?\d{3})*(?:,\d{1,2})?)\s*€\s*r[ée]colt", texte)
    if not m:
        raise SystemExit("Montant introuvable : cagnotte.json inchangé")
    return float(re.sub(r"[ \u00a0\u202f.]", "", m.group(1)).replace(",", "."))

if __name__ == "__main__":
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (site Retrouvons Luka)"})
    total = montant(urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))
    try:
        ancien = json.load(open("cagnotte.json"))["montant"]
    except Exception:
        ancien = None
    if total != ancien:
        maintenant = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        json.dump({"montant": total, "maj": maintenant}, open("cagnotte.json", "w"))
    print(total)
