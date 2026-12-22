from app.processor import process,score_payment
from app.producer import make_events
def ev(eid,time,amount=499,user="user-1",city="Pune",device="dev-1",pid=None):
    return {"event_id":eid,"payment_id":pid or eid,"user_id":user,"card_last4":"1234",
    "amount_inr":amount,"merchant":"Groceries","city":city,"device_id":device,"event_time":time}
def test_normal_payment_allowed():
    s,r,d=score_payment(ev("a","2026-12-22T09:00:00+00:00"),[]);assert (s,d)==(0,"allow")
def test_big_amount_new_device_city_jump_blocked():
    hist=[ev("a","2026-12-22T09:00:00+00:00")]
    s,r,d=score_payment(ev("b","2026-12-22T09:10:00+00:00",85000,city="Delhi",device="dev-x"),hist)
    assert s==90 and d=="block" and len(r)==3
def test_velocity_burst_flagged():
    events=[ev(str(i),f"2026-12-22T09:0{i}:00+00:00",4999) for i in range(6)]
    scored,stats=process(events);assert scored[-1]["decision"] in ("review","block")
    assert any("payments in 10 minutes" in x for x in scored[-1]["reasons"])
def test_dedup_watermark_dead_letter():
    e=ev("a","2026-12-22T09:00:00+00:00")
    scored,stats=process([e,dict(e),ev("b","2026-12-22T10:00:00+00:00"),
      ev("c","2026-12-22T09:05:00+00:00"),ev("d","2026-12-22T10:01:00+00:00",-5)])
    assert stats["duplicates_dropped"]==1 and stats["late_dropped"]==1 and stats["dead_letter"]==1
def test_full_stream_numbers_add_up():
    scored,stats=process(make_events())
    assert stats["received"]==stats["scored"]+stats["duplicates_dropped"]+stats["late_dropped"]+stats["dead_letter"]
    assert stats["block"]>=2 and stats["review"]>=3
