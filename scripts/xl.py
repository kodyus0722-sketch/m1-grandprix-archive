import json, openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from collections import defaultdict
D=json.load(open(__import__("os").path.join(__import__("os").path.dirname(__file__),"..","data","m1_data.json")))
wb=openpyxl.Workbook()
def sheet(ws,name,head,rows,widths):
    ws.title=name; ws.append(head)
    for r in rows: ws.append(r)
    for i,w in enumerate(widths): ws.column_dimensions[openpyxl.utils.get_column_letter(i+1)].width=w
    for c in ws[1]: c.fill=PatternFill("solid",fgColor="F3F3F3"); c.font=Font(bold=True)
    ws.freeze_panes="A2"
    ref=f"A1:{openpyxl.utils.get_column_letter(len(head))}{len(rows)+1}"
    t=Table(displayName=name.replace("・","_"),ref=ref); t.tableStyleInfo=TableStyleInfo(name="TableStyleLight1",showRowStripes=False); ws.add_table(t)
# 大会概要
rows=[]
for y in D:
    f=sorted([x for x in y["finalists"] if x["rank"]],key=lambda x:x["rank"])
    get=lambda k: f[k]["name"] if len(f)>k else ""
    top=max(y["finalists"],key=lambda x:x["score"] or 0) if f else None
    rev=[x["name"] for x in y["finalists"] if x["revival"]]
    rows.append([y["year"],y["edition"],get(0) or "（12/20決勝）",get(1),get(2),
      f"{top['name']}（{top['score']}点）" if top else "",rev[0] if rev else "",len(y["finalists"]),len(y["semis"]),
      y["entries"],y["date"],y["judges"],y["note"]])
ws=wb.active
sheet(ws,"大会概要",["年","回","優勝","準優勝","3位","1st最高得点","敗者復活","決勝組数","準決勝組数","エントリー数","決勝日","決勝審査員","備考"],rows,[7,5,18,18,18,24,16,8,9,11,12,40,30])
# 決勝結果
rows=[]
for y in D:
    for x in sorted(y["finalists"],key=lambda x:(x["rank"] or 99, x["order"] or 99)):
        rows.append([y["year"],x["rank"],x["name"],x["score"],x["fr_rank"],x["final_votes"],"○" if x["revival"] else "",x["order"],x["office"] or None,x["formed"]])
sheet(wb.create_sheet(),"決勝結果",["年","最終順位","コンビ名","1st得点","1st順位","最終決戦票","敗者復活","出番","所属","結成年"],rows,[7,8,20,8,8,9,8,6,18,8])
# 準決勝進出者
rows=[]
for y in D:
    for s in y["semis"]:
        rows.append([y["year"],s["name"],s["result"],"○" if s["wildcard"] else ""])
sheet(wb.create_sheet(),"準決勝進出者",["年","コンビ名","結果","ワイルドカード"],rows,[7,22,30,12])
# 準々決勝進出者（2015年〜）
rows=[]
for y in D:
    fin={f["name"]:f for f in y["finalists"]}; sem={s["name"]:s for s in y["semis"]}
    for n in y.get("qf",[]):
        if n in fin: r=("優勝" if fin[n]["rank"]==1 else (f"決勝{fin[n]['rank']}位" if fin[n]["rank"] else "決勝進出"))
        elif n in sem: r="準決勝"+("（ワイルドカード）" if sem[n]["wildcard"] else "")
        else: r="準々決勝敗退"
        o,fm=(y.get("info",{}).get(n) or [None,None])
        rows.append([y["year"],n,r,fm,(y["year"]-fm) if fm else None,o])
sheet(wb.create_sheet(),"準々決勝進出者",["年","コンビ名","最終到達","結成年","結成年数","所属（当時）"],rows,[7,24,20,8,8,18])
# コンビ別戦績
C=defaultdict(lambda:{"semi":[],"fin":[]})
for y in D:
    for s in y["semis"]: C[s["name"]]["semi"].append(y["year"])
    for x in y["finalists"]: C[x["name"]]["fin"].append((y["year"],x["rank"]))
rows=[]
for n,c in C.items():
    ranks=[r for _,r in c["fin"] if r]
    rows.append([n,len(set(c["semi"])),len(c["fin"]),sum(1 for r in ranks if r==1),min(ranks) if ranks else None,
      "、".join(f"{y}({r}位)" if r else f"{y}(未定)" for y,r in c["fin"]),"、".join(map(str,sorted(set(c["semi"]))))])
rows.sort(key=lambda r:(-r[2],-r[1],r[4] or 99,r[0]))
sheet(wb.create_sheet(),"コンビ別戦績",["コンビ名","準決勝進出回数","決勝進出回数","優勝回数","最高順位","決勝の成績","準決勝進出年"],rows,[22,10,10,8,8,40,50])
wb.save(__import__("os").path.join(__import__("os").path.dirname(__file__),"..","data","M1_data.xlsx"))
print(len(rows),"combos")
