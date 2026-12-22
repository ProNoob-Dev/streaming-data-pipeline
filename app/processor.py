"""Live fraud scoring: validate, dedup, watermark, then explainable risk rules."""
from datetime import datetime,timedelta
WATERMARK=timedelta(minutes=10)
def _valid(e): return bool(e.get("payment_id")) and bool(e.get("user_id")) and e.get("amount_inr",0)>0
def score_payment(e,history):
    t=datetime.fromisoformat(e["event_time"]);score=0;reasons=[];amt=e["amount_inr"]
    if amt>=50000: score+=40;reasons.append("very big amount")
    elif amt>=20000: score+=20;reasons.append("big amount")
    recent=[h for h in history if t-datetime.fromisoformat(h["event_time"])<=timedelta(minutes=10)]
    if len(recent)>=4: score+=40;reasons.append(f"{len(recent)+1} payments in 10 minutes")
    elif len(recent)>=2: score+=20;reasons.append(f"{len(recent)+1} payments in 10 minutes")
    if history:
        last=history[-1];gap=t-datetime.fromisoformat(last["event_time"])
        if last["city"]!=e["city"] and gap<=timedelta(hours=1):
            score+=30;reasons.append(f"city jump {last['city']} to {e['city']} in {int(gap.total_seconds()//60)} min")
        if e["device_id"] not in {h["device_id"] for h in history}:
            score+=20;reasons.append("new device")
    return score,reasons,("block" if score>=70 else "review" if score>=40 else "allow")
def process(events):
    seen=set();scored=[];dead=[];duplicates=late=0;newest=None;by_user={}
    for e in events:
        if not _valid(e): dead.append(e);continue
        if e["event_id"] in seen: duplicates+=1;continue
        seen.add(e["event_id"]);t=datetime.fromisoformat(e["event_time"])
        if newest and t<newest-WATERMARK: late+=1;continue
        newest=max(newest,t) if newest else t
        history=by_user.setdefault(e["user_id"],[])
        score,reasons,decision=score_payment(e,history)
        row={**e,"risk_score":score,"reasons":reasons,"decision":decision}
        history.append(row);scored.append(row)
    stats={"received":len(events),"scored":len(scored),
      **{d:sum(r["decision"]==d for r in scored) for d in ("allow","review","block")},
      "duplicates_dropped":duplicates,"late_dropped":late,"dead_letter":len(dead)}
    return scored,stats
