"""FastAPI: metrics, pipeline run, and score one payment live."""
import json
from pathlib import Path
from fastapi import FastAPI
from app.pipeline import run
from app.processor import score_payment
app=FastAPI(title="Live Payment Fraud Check");ROOT=Path(__file__).resolve().parent.parent
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/metrics")
def metrics():
    p=ROOT/"data"/"metrics.json"
    if not p.exists(): run()
    return json.loads(p.read_text())
@app.post("/pipeline/run")
def pipeline_run(): return run()["stats"]
@app.post("/check")
def check(payment:dict):
    history=payment.pop("history",[]);score,reasons,decision=score_payment(payment,history)
    return {"risk_score":score,"reasons":reasons,"decision":decision}
