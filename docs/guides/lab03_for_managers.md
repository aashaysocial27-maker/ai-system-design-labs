# Lab 3 · Budget & cache · a 15-minute guide for managers

**Concepts covered:** 5 Token budgets · 6 Context window management · 18 Prefix caching · 17 Semantic caching ·
20 Single-flight
**You need:** the playground link. No key.

## Why this matters to you
Every chat turn sends about 4,840 tokens to the model, and you pay for each. This step decides what goes in, caps
what each team may spend, and reuses work instead of paying for it again.

## 1 · What fits (4 min) · concepts 5, 6
Open **💰 3 · Budget & cache**, choose **everything** and click **Run**: Asha's 25 old turns don't fit the 8,000-token
limit. A short summary does, at a fraction of the cost.

## 2 · Read the instructions once (4 min) · concept 18
The 3,000 tokens of instructions are the same for every customer. Put them first and they're cached: **1.65¢ → 0.84¢**
a turn. Put the customer's name first and nothing can be cached.

## 3 · Reuse answers, carefully (5 min) · concepts 17, 20
Untick **Names and numbers must match**: *"When does the Bandra branch open?"* gets Andheri's answer. Tick it: no
wrong hits. And when 300 people ask the same general question in one second, single-flight makes one model call.

> **Takeaway:** a wrong answer from a cache is worse than no cache. Start strict; never cache personal questions.

## Questions to take back to your team
1. What's in our biggest prompt that the model doesn't need?
2. Is the fixed part of our prompt first, so it can be cached?
3. Which questions are the same for everyone, and which must never be cached?
