# Live Payment Fraud Check

Streaming data pipeline: every payment checked the moment it arrives.

**Live demo:** https://pronoob-dev.github.io/streaming-data-pipeline/

![Animated flow: payments topic, validate, dedup, watermark, risk score, decision](docs/flow.svg)

## What is this?

Payments arrive one by one, like a Kafka stream. Each payment is scored
in that same moment with simple, explainable rules:

| Signal | Points |
|---|---:|
| Amount Rs 50,000 or more | +40 |
| Amount Rs 20,000 or more | +20 |
| 5 or more payments in 10 minutes | +40 |
| City jump within 1 hour | +30 |
| New device | +20 |

Score under 40: **allow**. 40 to 69: **review**. 70 plus: **block**.
Every point carries a plain reason, the way a fraud analyst needs it.

Before scoring, the stream is cleaned the Spark Structured Streaming way:
broken rows go to a dead-letter list, duplicate events are counted once,
and events more than 10 minutes late are dropped by the watermark.

Demo run numbers, every event accounted for:

| Outcome | Payments |
|---|---:|
| Allowed | 605 |
| Sent to review | 8 |
| Blocked | 2 |
| Duplicates dropped | 18 |
| Late dropped | 12 |
| Broken rows | 2 |
| **Total received** | **647** |

Rs 1,49,000 was blocked on the spot. One blocked payment: Rs 85,000 for
travel, on a new device, in a different city 38 minutes after the last
payment. Score 90, blocked, with all three reasons written down.

On the [live demo](https://pronoob-dev.github.io/streaming-data-pipeline/)
you can send a normal, big, velocity-burst or city-jump payment through
the stages yourself and see the decision.

## How it runs for free

- The producer simulates a Kafka `payments` topic in plain Python, with
  normal payments plus fraud patterns mixed in. No paid key, no signup.
- Scoring rules are plain Python, same dedup and watermark ideas as
  Spark Structured Streaming, readable by anyone.
- Decisions land in Parquet and are queried with DuckDB.
- A GitHub Actions job reruns the pipeline every morning (07:00 IST) and
  refreshes the demo numbers. Those refresh commits come from the Actions
  bot; the code commits are mine.
- GitHub Pages serves the demo.

## Run it yourself

```bash
git clone https://github.com/ProNoob-Dev/streaming-data-pipeline
cd streaming-data-pipeline
pip install -r requirements.txt
python -m app.pipeline   # payments in, data/payments.parquet + metrics out
uvicorn app.api:app      # POST /check scores one payment live
pytest -q                # rule, velocity, dedup, watermark tests
```

## Layout

| File | What it does |
|---|---|
| `app/producer.py` | Kafka-style payment events, fraud patterns and stream noise |
| `app/processor.py` | Validate, dedup, watermark, risk scoring, decision |
| `app/pipeline.py` | End to end: Parquet write, DuckDB metrics, demo data |
| `app/api.py` | FastAPI app, including live `/check` |
| `docs/` | GitHub Pages demo with the animated stream and try-it |
| `tests/` | One test per rule, plus a full-run check |
