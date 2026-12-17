"""data/qf_raw/*.txt（準々決勝進出者の一覧）を読み、data/m1_data.json の各年に "qf" を追加する。

- 表記ゆれは NFKC と ALIAS でそろえる。
- ナタリーのまとめページは改名後の名前で載っているので、RENAMED で当時の名前に戻す。
- 準決勝進出者は必ず準々決勝に出ているので、一覧から抜けていれば補う（ADDED に記録）。
"""
import glob, json, pathlib, unicodedata

root = pathlib.Path(__file__).resolve().parent.parent
ALIAS = {"流れ星☆": "流れ星", "ゆにばー す": "ゆにばーす"}
# (改名後の名前, この年以前は当時の名前) -> 当時の名前
RENAMED = [("カーネーション", 2023, "THIS IS パン"), ("ガクテンソク", 2020, "学天即"), ("令和ロマン", 2018, "魔人無骨"), ("パピヨン", 2024, "バビロン")]


def N(s):
    s = unicodedata.normalize("NFKC", s.replace("_", " ")).strip()
    return ALIAS.get(s, s)


def to_then(name, year):
    for new, until, old in RENAMED:
        if name == new and year <= until:
            return old
    return name


path = root / "data/m1_data.json"
D = json.loads(path.read_text(encoding="utf-8"))
by = {y["year"]: y for y in D}
report = []
for f in sorted(glob.glob(str(root / "data/qf_raw/*.txt"))):
    year = int(pathlib.Path(f).stem)
    names, sources = [], []
    for part in pathlib.Path(f).read_text(encoding="utf-8").split("#")[1:]:
        head, body = part.split("\n", 1)
        sources.append(head.strip())
        names += [to_then(N(x), year) for x in body.split()]
    seen = []
    for n in names:
        if n not in seen:
            seen.append(n)
    added = [s["name"] for s in by[year]["semis"] if s["name"] not in seen]
    seen += added
    by[year]["qf"] = seen
    by[year]["qf_sources"] = sources
    by[year]["qf_added"] = added
    report.append(f"{year}: {len(seen)}組（補った組: {', '.join(added) or 'なし'}）")
for y in D:
    y.setdefault("qf", [])
path.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(report))
