# Lab 6 · Survive failure · a 15-minute guide for managers

**Concepts covered:** 19 Provider rate limits · 20 Timeouts · 21 Circuit breakers · 22 Model fallbacks · 23 Load shedding
**You need:** the playground link. No key.

## Why this matters to you
Providers fail. The worst failure isn't an error: it's a provider that accepts requests and never answers, so every
customer waits before finding out.

## 1 · Too much for one deployment (3 min) · concept 19
Open **🛟 6 · Survive failure** and click **Run**. At the peak, one deployment refuses 81% of requests; five refuse 4%.

## 2 · One safety net at a time (8 min) · concepts 20, 22, 21, 23
Read the ladder top to bottom, with Provider A hanging from 09:00:

| Add | Customer chats answered | 95% see first words within |
|---|---|---|
| nothing (one deployment, wait 30 s) | 66% | (a third fail; some wait 29 s) |
| 5 deployments | 76% | errors still take 30 s |
| a 3 s timeout | 76% | errors now take 3 s |
| fall back to Provider B | 100% | 3.7 s |
| a circuit breaker | 100% | **0.9 s** |
| load shedding | 100% | 0.9 s, with 212 background jobs shed |

> **Takeaway:** a fallback alone still makes everyone wait for the timeout. The breaker is what makes it fast.

## 3 · The breaker by hand (4 min) · concept 21
Type your own sequence of `ok` and `fail` and watch it open, rest, and test again.

## Questions to take back to your team
1. If our main provider hung now, how long would customers wait?
2. Have we actually tested our fallback provider?
3. What could we drop at the peak without customers noticing?
