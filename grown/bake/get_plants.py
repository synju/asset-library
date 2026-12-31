"""Downloads plant models (CC0) from Poly Haven into the folder given."""
import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
to, size, names = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=300) as r: return r.read()
def one(name):
    d = json.loads(fetch(f"https://api.polyhaven.com/files/{name}"))
    g = d["gltf"][size]["gltf"]; base = to / name; base.mkdir(parents=True, exist_ok=True)
    for path, url in [(f"{name}.gltf", g["url"])] + [(k, v["url"]) for k, v in g["include"].items()]:
        assert ".." not in path and not path.startswith("/")
        f = base / path; f.parent.mkdir(exist_ok=True)
        if not f.exists(): f.write_bytes(fetch(url))
    for k in d:                       # masks are not part of the gltf
        if "alpha" in k.lower() or "mask" in k.lower() or "transl" in k.lower():
            p = d[k].get(size, {}).get("png") or d[k].get(size, {}).get("jpg")
            if p: (base / "textures" / f"{k}.{p['url'].rsplit('.')[-1]}").write_bytes(fetch(p["url"]))
    return name
with ThreadPoolExecutor(5) as pool:
    for n in pool.map(one, names): print(n)
