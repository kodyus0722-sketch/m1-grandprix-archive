"""data/m1_data.json から data/data.json を作り、src/app.html に埋め込んで index.html を出力する。"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((root / "data/m1_data.json").read_text(encoding="utf-8"))
# 決勝のネタの題名（通称）とキャッチコピー（data/neta.tsv、出典はファイル先頭）
NETA = {}
for line in (root / "data/neta.tsv").read_text(encoding="utf-8").splitlines():
    if line and not line.startswith("#"):
        yr, name, catch, n1, n2, _src = line.split("\t")
        NETA[(int(yr), name)] = [catch, n1, n2]
# 審査員別の得点（data/judge_scores.tsv）と最終決戦の投票先（data/judge_votes.tsv）
SHORT = {"西川きよし":"きよし","青島幸男":"青島","春風亭小朝":"小朝","ラサール石井":"石井","鴻上尚史":"鴻上","松本人志":"松本","島田紳助":"紳助",
 "立川談志":"談志","中田カウス":"カウス","島田洋七":"洋七","大竹まこと":"大竹","南原清隆":"南原","渡辺正行":"渡辺","オール巨人":"巨人",
 "上沼恵美子":"上沼","東国原英夫":"東国原","宮迫博之":"宮迫","佐藤哲夫":"佐藤","石田明":"石田","富澤たけし":"富澤","徳井義実":"徳井",
 "吉田敬":"吉田","岩尾望":"岩尾","増田英彦":"増田","博多大吉":"大吉","塙宣之":"塙","立川志らく":"志らく","山田邦子":"邦子",
 "海原ともこ":"ともこ","若林正恭":"若林","山内健司":"山内","柴田英嗣":"柴田","駒場孝":"駒場","後藤輝基":"後藤",
 "一般審査（札幌）":"札幌","一般審査（大阪）":"大阪","一般審査（福岡）":"福岡"}
JS = {}
def rows(fn):
    for line in (root / fn).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"): yield line.split("\t")
for yr, name, j, sc in rows("data/judge_scores.tsv"):
    k = JS.setdefault(int(yr), {"j": [], "s": {}, "v": {}})
    if j not in k["j"]: k["j"].append(j)
    k["s"].setdefault(name, []).append(int(sc))
for yr, j, name in rows("data/judge_votes.tsv"):
    JS[int(yr)]["v"][j] = name
for k in JS.values(): k["a"] = [SHORT.get(j, j) for j in k["j"]]
out = []
for y in D:
    out.append({
        "y": y["year"], "e": y["edition"], "d": y["date"], "n": y["entries"],
        "j": [s.strip() for s in y["judges"].split(",") if s.strip()], "note": y["note"],
        "f": [[x["name"], x["rank"], x["score"], x["fr_rank"], x["final_votes"], 1 if x["revival"] else 0,
               x["order"], x["office"], x["formed"]] + NETA.get((y["year"], x["name"]), ["", "", ""]) + [x.get("entry_no")] for x in y["finalists"]],
        "s": [[s["name"], s["result"], 1 if s["wildcard"] else 0] for s in y["semis"]],
        "q": y.get("qf", []),
        "i": y.get("info", {}),
        "k": JS.get(y["year"]),
    })
compact = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
(root / "data/data.json").write_text(compact, encoding="utf-8")
# 2026年大会の特設タブ用（敗者復活戦のブロック、審査員、放送情報など。出典つき）
live = json.dumps(json.loads((root / "data/m1_2026.json").read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
html = (root / "src/app.html").read_text(encoding="utf-8").replace("const D=__DATA__;", "const D=" + compact + ";").replace("const L=__LIVE__;", "const L=" + live + ";")
(root / "index.html").write_text(html, encoding="utf-8")
print("index.html を更新しました")
