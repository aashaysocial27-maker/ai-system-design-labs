# Lab 4 · Serve the model · a 15-minute guide for managers

**Concepts covered:** 21 Throughput vs latency · 22 Continuous batching · 23 PagedAttention · 24 Speculative
decoding · 25 vLLM
**You need:** the playground link. No key (the GPU is simulated).

## Why this matters to you
If you run models on your own GPUs, these four techniques decide how many customers one GPU can serve, and so
what each answer costs. Open-source servers such as vLLM do all of them.

## 1 · More at once, each a bit slower (4 min) · concept 21
Open **⚙️ 4 · Serve the model** and click **Run**. From 1 to 32 conversations at once, the GPU writes about 80 → 1,600
tokens a second; each user's speed drops from about 80 to 50.

## 2 · Don't wait for the slowest (4 min) · concepts 22, 23
Static batches wait for their longest reply: a median 20 s before the first token. Continuous batching: 0.1 s.
Paged memory fits about 121 conversations where reserved memory fits 36.

## 3 · Guess ahead (4 min) · concept 24
A small draft model guesses, the big model checks. When the draft is right 70% of the time, replies come about
2.3× faster, and they're exactly what the big model would have written.

> **Takeaway:** ask "which server, batching continuously?" before buying more GPUs.

## Questions to take back to your team
1. Do we run models ourselves, and on what server?
2. What's the slowest reply speed our users will accept?
3. How many conversations does one of our GPUs hold at once?
