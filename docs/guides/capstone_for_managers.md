# Capstone · a reading guide for managers

Learners design HelpDesk for a million chat turns a day and hand you a **one-page summary**. Here's how to read it.

## What's on the page
- **Recommendation:** what to build, what it costs, the main risk, in a sentence or two.
- **Design:** the levers they chose (routing, caches, deployments, timeout, fallback, breaker, shedding, tenant
  budgets).
- **Salary day:** customer chats answered at 09:00 with Provider A down, and how fast the first words came. The
  target: every chat answered, 95% within 1 s.
- **Cost:** per chat turn and per month, against the naive design (1.65¢, about $494,000 a month).

## Questions to ask
1. What happens if Provider B fails too? (Our own model is the last fallback.)
2. Which lever saves the most, and what's its risk? (Usually caching: ask how wrong hits are prevented.)
3. Which numbers are simulated, and how would we measure them for real?
4. Who is on call when the breaker opens?

The design is also saved as `helpdesk_design.json`, which the end-to-end build reads.
