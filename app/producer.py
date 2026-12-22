"""Kafka-style payment producer (simulated): normal payments plus fraud patterns and stream noise."""
import random
from datetime import datetime, timedelta, timezone
CITIES=["Pune","Mumbai","Bengaluru","Delhi","Hyderabad"]
MERCHANTS=["Groceries","Fuel","Pharmacy","Electronics","Travel","Food delivery"]
def _pay(i,user,amount,city,device,when,merchant="Groceries"):
    return {"event_id":f"evt-{i:04d}","payment_id":f"PAY-{1000+i}","user_id":user,
    "card_last4":str(1000+sum(map(ord,user))%9000),"amount_inr":amount,"merchant":merchant,
    "city":city,"device_id":device,"event_time":when.isoformat()}
def make_events(count=600,seed=42):
    rng=random.Random(seed); start=datetime(2026,12,22,9,0,tzinfo=timezone.utc)
    users=[f"user-{n:02d}" for n in range(1,61)]; home={u:rng.choice(CITIES) for u in users}
    events=[_pay(i,(u:=rng.choice(users)),rng.choice([199,349,499,899,1499,2499,4999]),home[u],f"dev-{u}",start+timedelta(seconds=30*i),rng.choice(MERCHANTS)) for i in range(count)]
    t=start+timedelta(hours=5,minutes=10); n=count
    for k in range(8):
        events.append(_pay(n,"user-07",4999,home["user-07"],"dev-user-07",t+timedelta(seconds=30*k),"Electronics"));n+=1
    far=next(c for c in CITIES if c!=home["user-12"])
    events.append(_pay(n,"user-12",85000,far,"dev-unknown-9",t+timedelta(minutes=6),"Travel"));n+=1
    events.append(_pay(n,"user-12",64000,next(c for c in CITIES if c not in (home["user-12"],far)),"dev-unknown-10",t+timedelta(minutes=8),"Electronics"));n+=1
    events.append(_pay(n,"user-20",2999,home["user-20"],"dev-user-20",t+timedelta(minutes=10)));n+=1
    far20=next(c for c in CITIES if c!=home["user-20"])
    events.append(_pay(n,"user-20",45000,far20,"dev-user-20",t+timedelta(minutes=15),"Travel"));n+=1
    for k,u in enumerate(["user-31","user-44","user-52"]):
        events.append(_pay(n,u,28000,home[u],f"dev-new-{k}",t+timedelta(minutes=18+k),"Electronics"));n+=1
    events+=[dict(e) for e in rng.sample(events[:count],18)]
    for e in rng.sample(events[:count],12):
        late=dict(e);late["event_id"]+="-late";late["payment_id"]+="-L";events.append(late)
    events.append({"event_id":"evt-bad-1","payment_id":"PAY-X","user_id":"user-01","card_last4":"0000","amount_inr":-50,"merchant":"?","city":"Pune","device_id":"dev-user-01","event_time":start.isoformat()})
    events.append({"event_id":"evt-bad-2","payment_id":"","user_id":"","card_last4":"","amount_inr":100,"merchant":"","city":"","device_id":"","event_time":start.isoformat()})
    return events
