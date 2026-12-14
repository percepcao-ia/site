"""Converte matérias soltas (src/content/posts/**) em edições diárias unificadas (src/content/edicoes/).
Uso único para a prévia; a migração definitiva usa scripts/migrar_wordpress.py."""
import pathlib, re, json, collections, sys
import yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = sorted((ROOT / "src/content/posts").rglob("*.md"))
eds = collections.defaultdict(list)
for f in src:
    t = f.read_text(encoding="utf-8")
    _, fm, body = t.split("---", 2)
    d = yaml.safe_load(fm)
    date = str(d["date"])[:10] if not hasattr(d["date"], "isoformat") else d["date"].isoformat()[:10]
    eds[date].append((str(d["date"]), {"category": d.get("category", "Brasil"), "title": d["title"], "image": d.get("image"), "text": body.strip()}, d))
out = ROOT / "src/content/edicoes"; out.mkdir(parents=True, exist_ok=True)
for date, items in eds.items():
    items.sort(key=lambda x: x[0])
    y, m, dd = date.split("-")
    slug = f"{dd}-{m}-{y}"
    first = items[0][2]
    fm = {"title": f"{dd}/{m}/{y}", "date": f"{date}T09:00:00-03:00", "slug": slug,
          "cover": next((s["image"] for _, s, _ in items if s["image"]), None),
          "stories": [s for _, s, _ in items]}
    for k in ("audio", "video"):
        if first.get(k): fm[k] = first[k]
    fm = {k: v for k, v in fm.items() if v is not None}
    (out / f"{date}.md").write_text("---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000) + "---\n", encoding="utf-8")
print(len(eds), "edições")
