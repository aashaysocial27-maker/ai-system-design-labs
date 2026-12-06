# Lab 0 · From RAG to production · a 15-minute guide for managers

**Concepts covered:** the bridge from the RAG track: per-answer numbers, multiplied by a million a day
**You need:** the playground link. No key.

## Why this matters to you
A RAG assistant that works for one question can still fail at 09:00 on salary day, when 35 chats arrive a second
and a provider stops answering. This track is about that minute: speed, failure and the bill.

## 1 · Salary day, twice (7 min)
Open **🌉 0 · From RAG to production** and click **Run 09:00 on salary day**. The naive app (the RAG capstone as it
stands: one deployment, one model, no plan B) answers **none** of about 5,300 customer chats. The designed system
answers all of them, 95% with first words within 0.9 s.

## 2 · Asha's turn (5 min)
The last table follows Asha's question through every stage: 0.61 s to her first words via Provider B, for 0.84¢.
Each row names the concept behind it, and the earlier concept it builds on.

> **Takeaway:** the model is one stage of nine. Most of the speed, reliability and cost is decided around it.

## 3 · How many at once? (3 min)
35 chats a second × about 4 s each = **140 replies being written at once** (Little's law). Every capacity number in
the track starts here.

## Questions to take back to your team
1. What's our busiest minute, and how many requests arrive in it?
2. If our main provider stopped answering then, what would customers see?
3. Who owns the cost per chat turn?
