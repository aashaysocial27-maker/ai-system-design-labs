# Lab 7 · Scale & spend · a 15-minute guide for managers

**Concepts covered:** 10 Async job pipelines · 27 Batch inference · 26 GPU vs API cost · 13 Cost optimization
**You need:** the playground link. No key.

## Why this matters to you
What customers wait for, where models run, and what each chat turn costs are design choices, not accidents.

## 1 · Reply first, then do the work (4 min) · concept 10
Open **📈 7 · Scale & spend**. In line, Asha waits 9.4 s for her dispute, a staff summary and an SMS; queued, 4.0 s.
Untick **Idempotency key**: a retried job opens a second dispute.

## 2 · Tonight's summaries (2 min) · concept 27
200,000 summaries as a batch job cost half, done by morning, without using peak capacity.

## 3 · Rent per token or run it yourself (4 min) · concept 26
For the triage model, two own GPUs ($3,024 a month) beat the API ($5,625) above about 540,000 messages a day, if
someone runs them well.

## 4 · The bill, lever by lever (5 min) · concept 13

| Lever | Cost per turn |
|---|---|
| everything to the mid model | 1.65¢ |
| + routing | 1.06¢ |
| + prefix caching | 0.61¢ |
| + shorter prompts | 0.43¢ |
| + semantic cache | 0.37¢ |

The decks end at 0.70¢ with different assumptions. Trust the **order**, not the last digit.

> **Takeaway:** route first, then cache, then trim. Put cost per turn on the dashboard.

## Questions to take back to your team
1. What do users wait for that could happen after the reply?
2. Can every retried job run twice safely?
3. What's our cost per turn today?
