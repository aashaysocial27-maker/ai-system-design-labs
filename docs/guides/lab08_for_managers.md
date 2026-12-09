# Lab 8 · Find the slow step · a 15-minute guide for managers

**Concepts covered:** 28 Latency waterfall · 29 Latency budgets · 30 Parallel calls · 31 Constrained generation ·
32 Context compression · 33 Prompt optimisation for speed
**You need:** the playground link. No key.

## Why this matters to you
"It's slow" starts arguments. A waterfall ends them: it shows which step takes the time and which team owns it.

## 1 · Where the seconds go (4 min) · concepts 28, 29
Open **⏱️ 8 · Find the slow step** and press **Run** with every box unticked. Asha waits 6.75 s for half of
customers and 9.0 s for 1 in 20 (p95). The promise is 3 s, 4.5 s, and first words within 2 s.
Nine steps are on budget. One isn't: **writing the answer** takes 4.4 s against a 1.7 s budget.

## 2 · Stop waiting for what you don't need (2 min) · concept 30
Tick **Parallel calls**. The guardrail, the rewrite and the account lookup run at once. The first words now arrive
within 1.8 s, at no cost. The whole answer is still too slow.

## 3 · Ask for less writing (4 min) · concept 31
Tick **Constrained generation**: a short, structured answer instead of four friendly paragraphs. p95 falls from 8.1 s
to 4.0 s, and cost falls by a quarter. Move the slider to 350 to see why: every output token is about 12 ms.

## 4 · Send less, cache more (3 min) · concepts 32, 33
Tick **Context compression** and **Prompt optimisation**. Little time saved, a lot of money: every target is met,
and the bill falls from about $399,000 to $137,000 a month at a million answers a day.

| Version | p95 | First words p95 | ¢ an answer |
|---|---|---|---|
| as built | 9.0 s | 2.6 s | 1.33 |
| + parallel calls | 8.1 s | 1.8 s | 1.33 |
| + constrained generation | 4.0 s | 1.8 s | 1.00 |
| + context compression | 3.9 s | 1.7 s | 0.65 |
| + prompt optimisation | 3.8 s | 1.7 s | 0.46 |

> **Takeaway:** measure before you change anything. The slow step is usually the model's writing, and the fix is
> usually asking for less of it. Check quality again after every lever.

## Questions to take back to your team
1. Do we have a trace for one real request? Which bar is longest?
2. Who owns each step's budget, and does the sum fit the promise?
3. How long are our answers, and does every token help the customer?
