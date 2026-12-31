#!/usr/bin/env python3
"""Publikon katalogun e blerësit nga të dhënat e app-it Porositë. Shiko README.md.

  python3 mjete/publiko.py art.jsonl dosja-e-fotove pub.json

art.jsonl        : dokumentet e koleksionit `art` (një JSON për rresht, {id, data:{items:[...]}})
dosja-e-fotove   : fotot e ngarkuara nga app-i, me emrin <id> ose <id>.jpg (id = fusha `im`)
pub.json (dalje) : shkruhet te dokumenti cfg/pub i app-it PASI të jetë bërë push
"""
import datetime, json, os, re, sys, unicodedata
from PIL import Image, ImageOps

art, photos, out = sys.argv[1:4]
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
page = os.path.join(root, "atdheindex.html")
foto = os.path.join(root, "foto")
html = open(page, encoding="utf-8").read()
OLD = json.loads(re.search(r"const C=(\[\[.*?\]\]),\$=", html).group(1))


def slug(n):
    n = "".join(c for c in unicodedata.normalize("NFD", n) if not 0x300 <= ord(c) <= 0x36F)
    return re.sub(r"[^A-Za-z0-9]+", "-", n).strip("-").lower()


docs = []
for line in open(art, encoding="utf-8"):
    if line.strip().startswith("{"):
        d = json.loads(line)
        docs.append(d.get("data") or d)
docs = [d for d in docs if d.get("items")]
if not docs:
    sys.exit("Nuk u gjet asnjë artikull: nuk publikohet asgjë.")
docs.sort(key=lambda d: (d.get("o") or 0, d.get("id", "")))
items = [c for d in docs for c in d["items"]]

C, F, pub, missing = [], {}, [], []
for c in items:
    u = c.get("u") or 0
    price = (c.get("pk") if u and c.get("pk") else c.get("p")) or 0
    if not c.get("n"):
        continue
    # SKA STOK: 1 e shënuar, 0 e hequr me dorë, pa fushë = automatike kur s'ka çmim (njësoj si oos() te app-i)
    out_of_stock = 1 if c.get("os") == 1 or (c.get("os") != 0 and not price) else 0
    im, name = c.get("im") or "", ""
    if im and im != "-":
        name = slug(c["n"]) + "-" + im[:8]
        if not os.path.exists(f"{foto}/{name}.webp"):
            src = next((p for p in (f"{photos}/{im}", f"{photos}/{im}.jpg", f"{photos}/{im}.jpeg", f"{photos}/{im}.png", f"{photos}/{im}.webp") if os.path.exists(p)), None)
            if src:
                i = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
                i.thumbnail((500, 500))
                i.save(f"{foto}/{name}.webp", quality=82)
            else:
                missing.append(f"{c['n']}: {im}")
                continue
    elif im != "-":
        name = next((s for s in map(slug, [c["n"]] + (c.get("al") or [])[::-1]) if os.path.exists(f"{foto}/{s}.webp")), "")
    row = [c["n"], price, u if c.get("pk") or not price else 0, c.get("b") or "", c.get("g") or ""]
    C.append(row + [out_of_stock])
    pub.append(row + [im, out_of_stock])
    if name:
        F[c["n"]] = name
if missing:
    sys.exit("Mungojnë fotot (shkarkoji dhe provo përsëri):\n" + "\n".join(missing))

V = datetime.datetime.now().strftime("%Y%m%d%H%M")
names = {c["n"].lower() for c in items if c.get("n")}
AL = sorted({a for c in items for a in (c.get("al") or []) if a.lower() not in names})
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
for pat, new in ((r"const C=\[\[.*?\]\],\$=", "const C=" + js(C) + ",$="), (r"const F=\{.*?\};", "const F=" + js(F) + ";"), (r"const AL=\[.*?\];", "const AL=" + js(AL) + ";"), (r'const V="[^"]*"', f'const V="{V}"')):
    html, n = re.subn(pat, lambda m: new, html, count=1, flags=re.S)
    assert n == 1, pat
open(page, "w", encoding="utf-8").write(html)
json.dump({"v": V, "i": pub}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
old, now = {c[0]: c for c in OLD}, {c[0]: c for c in C}
print(f"Versioni {V}: {len(C)} artikuj, {len(F)} me foto")
print("Të rinj:", [n for n in now if n not in old], "\nTë hequr:", [n for n in old if n not in now])
print("SKA STOK:", [c[0] for c in C if c[5]])
print("Çmime të ndryshuara:", [(n, old[n][1], now[n][1]) for n in now if n in old and old[n][1] != now[n][1]])
