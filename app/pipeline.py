"""Payments in, fraud decisions out: Parquet, DuckDB metrics, demo data."""
import json
from collections import Counter
from pathlib import Path
import duckdb
from app.processor import process
from app.producer import make_events
ROOT=Path(__file__).resolve().parent.parent
def run(root=ROOT):
    scored,stats=process(make_events());data=root/"data";data.mkdir(exist_ok=True)
    parquet=data/"payments.parquet";con=duckdb.connect()
    con.execute("CREATE TABLE payments (payment_id VARCHAR,user_id VARCHAR,amount_inr INTEGER,merchant VARCHAR,city VARCHAR,risk_score INTEGER,decision VARCHAR,event_time TIMESTAMP)")
    con.executemany("INSERT INTO payments VALUES (?,?,?,?,?,?,?,?)",[(r["payment_id"],r["user_id"],r["amount_inr"],r["merchant"],r["city"],r["risk_score"],r["decision"],r["event_time"]) for r in scored])
    con.execute(f"COPY payments TO '{parquet}' (FORMAT PARQUET)")
    q=lambda sql:con.execute(sql).fetchall()
    flagged=[r for r in scored if r["decision"]!="allow"]
    metrics={"stats":stats,
      "amount_checked_inr":q("SELECT SUM(amount_inr) FROM payments")[0][0],
      "amount_blocked_inr":q("SELECT COALESCE(SUM(amount_inr),0) FROM payments WHERE decision='block'")[0][0],
      "by_decision":[{"decision":d,"payments":n,"amount_inr":a} for d,n,a in q("SELECT decision,COUNT(*),SUM(amount_inr) FROM payments GROUP BY 1 ORDER BY 2 DESC")],
      "by_city":[{"city":c,"payments":n,"flagged":f} for c,n,f in q("SELECT city,COUNT(*),SUM(CASE WHEN decision<>'allow' THEN 1 ELSE 0 END) FROM payments GROUP BY 1 ORDER BY 2 DESC")],
      "top_reasons":[{"reason":r,"count":n} for r,n in Counter(("many payments in 10 minutes" if "payments in" in x else "city jump" if x.startswith("city jump") else x) for row in flagged for x in row["reasons"]).most_common(5)],
      "flagged":[{k:r[k] for k in ("payment_id","user_id","amount_inr","merchant","city","risk_score","reasons","decision")} for r in sorted(flagged,key=lambda r:-r["risk_score"])[:10]],
      "sample_events":[{k:r[k] for k in ("payment_id","user_id","amount_inr","city","risk_score","decision")} for r in scored[:8]]}
    (data/"metrics.json").write_text(json.dumps(metrics,indent=2))
    (root/"docs"/"demo.json").write_text(json.dumps(metrics,indent=2))
    print(f"received={stats['received']} allow={stats['allow']} review={stats['review']} block={stats['block']} dup={stats['duplicates_dropped']} late={stats['late_dropped']} dead={stats['dead_letter']} blocked=Rs {metrics['amount_blocked_inr']:,}")
    return metrics
if __name__=="__main__": run()
