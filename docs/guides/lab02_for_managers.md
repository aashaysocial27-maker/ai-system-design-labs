# Lab 2 · Gateway & route · a 15-minute guide for managers

**Concepts covered:** 16 LLM gateway · 2 Model routing · 12 RAG vs fine-tuning
**You need:** the playground link. A Claude or OpenAI key (optional) makes the gateway call a real model.

## Why this matters to you
Three apps, four providers, many keys. A **gateway** is one front door: one place to change providers, cap tenants
and log every call. **Routing** sends each question to the cheapest model that answers it well.

## 1 · One front door (5 min) · concept 16
Open **🔀 2 · Gateway & route**, keep **Provider A is down** ticked and click **Call through the gateway**. The log
shows A failing and B answering: the app asked for `helpdesk-chat` and never knew. Try the stolen key: rejected.

## 2 · The right model for each question (6 min) · concept 2
Click **Route it**. On 40 test questions, routing gets the same 38 right as "everything to the mid model", for about
$40,000 a month less. The biggest model adds nothing here.

> **Takeaway:** test a smaller model on your real questions before paying for a bigger one.

## 3 · Where the policies live (4 min) · concept 12
The fee table changes most months. A model fine-tuned in August still quotes the old reversal time; RAG updates in
minutes and cites its source. Fine-tune for tone, look facts up.

## Questions to take back to your team
1. How many places in our code hold a provider key?
2. What share of our questions really need our biggest model?
3. Are any monthly-changing facts baked into prompts or fine-tunes?
