"""各年・各コンビの「当時の所属」と「結成年」をまとめ、data/m1_data.json の各年に "info" として追加する。

所属は、その年の資料で確かめられたものだけを入れる。
  - 決勝進出者：m1_data.json の決勝データ（各年の記事）
  - 準決勝敗退組（2015〜2025年）：data/info_raw/semis_wiki.txt（各年のWikipedia記事の敗者復活戦の表）
  - EXTRA：個別の記事で確かめたもの
結成年は変わらない情報なので、ほかの年の資料で分かっていれば、その年にも入れる。
"""
import json, pathlib, unicodedata
from collections import defaultdict

root = pathlib.Path(__file__).resolve().parent.parent
OFFICE = {"吉本興業": "吉本", "よしもとクリエイティブ・エージェンシー": "吉本", "サンミュージックプロダクション": "サンミュージック",
          "ワタナベエンターテインメント": "ワタナベ", "ソニー・ミュージックアーティスツ": "SMA", "太田プロダクション": "太田プロ",
          "プロダクション人力舎": "人力舎", "プロダクション人力舎/SMA": "人力舎/SMA", "サンミュージック": "サンミュージック"}
def short(o):
    o = o.strip()
    if "吉本" in o or o.startswith("よしもとクリエイティブ"):
        return "吉本"
    return OFFICE.get(o, o)


# 2026年：お笑いナタリー（2026年12月）で人力舎所属と確認
EXTRA = {(2026, "真空ジェシカ"): ("人力舎", None), (2026, "しんみ"): ("人力舎", None)}


path = root / "data/m1_data.json"
D = json.loads(path.read_text(encoding="utf-8"))
dated = {}  # (year, name) -> (office, formed)
for y in D:
    for f in y["finalists"]:
        if f["office"] or f["formed"]:
            dated[(y["year"], f["name"])] = (f["office"] or None, f["formed"])
for line in (root / "data/info_raw/semis_wiki.txt").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    yr, name, office, formed = line.split("|")
    name = unicodedata.normalize("NFKC", name).strip()
    if "/" in name and name.index("/") <= 4:  # 「テ/天竺鼠」のような索引の頭文字を外す
        name = name.split("/", 1)[1]
    dated.setdefault((int(yr), name), (short(office), int(formed)))
# M-1公式サイトのコンビページ（2026年12月取得）：所属は2026年大会のもの
for line in (root / "data/info_raw/official_2026.txt").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    name, formed, office = line.split("|")
    dated[(2026, name)] = (short(office), int(formed))
# 各コンビのWikipedia記事（weblio経由）：結成年はどの年にも使い、所属は記事の版の年の大会にだけ使う
entries = defaultdict(set)
for y in D:
    for n in set(y.get("qf", [])) | {s["name"] for s in y["semis"]}:
        entries[n].add(y["year"])
wiki_formed = {}
for line in (root / "data/info_raw/wiki_combos.txt").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    name, formed, office, ver = (line.split("|") + ["", "", ""])[:4]
    if formed:
        wiki_formed[name] = int(formed)
    if office and ver:
        vy = int(ver[:4])
        if vy in entries[name] and (vy, name) not in dated:
            dated[(vy, name)] = (short(office), int(formed) if formed else None)
# M-1公式サイトの各コンビページ（2026年12月取得）：結成年はどの年にも使い（ほかの資料より優先）、
# 所属はページに載っている最新の出場年の大会にだけ使う（エントリーのたびに更新されるため）
official_formed = {}
for line in (root / "data/info_raw/official_more.txt").read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    name, formed, office, cid, last = line.split("|")
    if formed:
        official_formed[name] = int(formed)
    if office and cid != "0" and int(last) in entries[name] and (int(last), name) not in dated:
        dated[(int(last), name)] = ("/".join(short(o) for o in office.split("/")), int(formed) if formed else None)
for k, v in EXTRA.items():
    o, f = dated.get(k, (None, None))
    dated[k] = (v[0] or o, v[1] or f)

formed_by = defaultdict(dict)
for (yr, n), (o, f) in dated.items():
    if f:
        formed_by[n][yr] = f


def formed_for(n, yr):
    if n in official_formed:
        return official_formed[n]
    if (yr, n) in dated and dated[(yr, n)][1]:
        return dated[(yr, n)][1]
    if formed_by[n]:
        return formed_by[n][max(formed_by[n])]  # いちばん新しい資料の値
    return wiki_formed.get(n)


total = withf = witho = 0
for y in D:
    names = set(y.get("qf", [])) | {s["name"] for s in y["semis"]} | {f["name"] for f in y["finalists"]}
    info = {}
    for n in names:
        o = dated.get((y["year"], n), (None, None))[0]
        f = formed_for(n, y["year"])
        if o or f:
            info[n] = [o, f]
        if n in y.get("qf", []):
            total += 1
            withf += bool(f)
            witho += bool(o)
    y["info"] = info
path.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"準々決勝の延べ{total}組のうち、結成年あり {withf}、当時の所属あり {witho}")
