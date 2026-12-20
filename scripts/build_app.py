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
out = []
for y in D:
    out.append({
        "y": y["year"], "e": y["edition"], "d": y["date"], "n": y["entries"],
        "j": [s.strip() for s in y["judges"].split(",") if s.strip()], "note": y["note"],
        "f": [[x["name"], x["rank"], x["score"], x["fr_rank"], x["final_votes"], 1 if x["revival"] else 0,
               x["order"], x["office"], x["formed"]] + NETA.get((y["year"], x["name"]), ["", "", ""]) for x in y["finalists"]],
        "s": [[s["name"], s["result"], 1 if s["wildcard"] else 0] for s in y["semis"]],
        "q": y.get("qf", []),
        "i": y.get("info", {}),
    })
compact = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
(root / "data/data.json").write_text(compact, encoding="utf-8")
# 2026年大会の特設タブ用（敗者復活戦のブロック、審査員、放送情報など。出典つき）
live = json.dumps(json.loads((root / "data/m1_2026.json").read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
html = (root / "src/app.html").read_text(encoding="utf-8").replace("const D=__DATA__;", "const D=" + compact + ";").replace("const L=__LIVE__;", "const L=" + live + ";")
(root / "index.html").write_text(html, encoding="utf-8")
print("index.html を更新しました")
