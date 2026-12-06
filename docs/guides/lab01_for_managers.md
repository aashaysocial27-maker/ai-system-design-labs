# Lab 1 · Arrive · a 15-minute guide for managers

**Concepts covered:** 14 CDN · 1 Load balancing · 11 Multi-tenant isolation
**You need:** the playground link. No key.

## Why this matters to you
Before any model runs, the chat screen must load, the message must reach a healthy server, and the platform must
know whose request it is. Get these wrong and the model's speed doesn't matter.

## 1 · Static files from nearby (3 min) · concept 14
Open **🚪 1 · Arrive**, untick **CDN** and click **Run**: the chat screen takes 568 ms. With the CDN: 402 ms.
Personal data still comes from the data centre.

## 2 · Spreading the chats (6 min) · concept 1
**Least connections** gives the shortest waits. Now untick **Health checks**: almost every chat fails, because the
dead server fails instantly and so always looks the least busy.

> **Takeaway:** a load balancer is only as good as its health checks.

## 3 · Whose request is it? (6 min) · concept 11
Business banking starts 3,000 summaries at 09:00. Untick **Fair queue per tenant**: Retail customers wait over a
minute. Tick it: under 0.1 s. A burst slows only the tenant that caused it.

## Questions to take back to your team
1. Which of our files could come from a CDN, and which must not?
2. How fast do our load balancers take an unhealthy server out?
3. Can one team's batch job slow everyone else down?
