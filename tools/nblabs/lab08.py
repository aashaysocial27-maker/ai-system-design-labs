"""Capstone · Design HelpDesk for a million chat turns a day, prove it survives salary day, price it, and write the
one-page summary. Saves helpdesk_design.json for the end-to-end build."""
from nbcommon import SETUP, code, colab_badge, md
from sdlab import concepts

NAME = "08_capstone"

CELLS = [
    md(f"""
# Capstone · HelpDesk at a million chat turns a day

{colab_badge(NAME)}

**Time:** about 90 minutes · **Level:** all · **Runs:** free, no key needed

Your job: choose a setting for every lever in this track, prove the design survives **09:00 on salary day with
Provider A down**, price it at a million turns a day, and write the one-page summary a manager needs to say yes.
The design is saved to `helpdesk_design.json`, which the end-to-end build reads next.

> ### 🎯 Concepts used
> All seven steps: **1** arrive (14, 1, 11) · **2** gateway & route (16, 2, 12) · **3** budget & cache (5, 6, 18,
> 17, 20) · **4** serve (21-25) · **5** stream (3, 4) · **6** survive failure (7, 8, 9, 15, 19) · **7** scale &
> spend (10, 27, 26, 13).

{concepts.back_box(13, 2, 18, 15)}

| Step | You do | Time |
|---|---|---|
| 1 | Measure the naive design | 10 min |
| 2 | Write down your design | 15 min |
| 3 | Run salary day; fix what fails | 30 min |
| 4 | Price it | 10 min |
| 5 | The one-page summary, and save it | 25 min |
"""),
    md("## Setup"),
    code(SETUP),
    code('''# Load a tool to copy a design with some settings changed.
#   Why: you change levers without touching the original.
from dataclasses import replace
# Load tools to show formatted text and tables in the notebook.
#   Why: the decision is made from side-by-side numbers.
from IPython.display import Markdown, display
# Load the course helpers: the capstone, prices and the traffic simulator.
#   Why: the capstone puts every earlier lab together into one decision.
from sdlab import capstone, prices, traffic'''),
    md("## Step 1 · The naive design: the RAG capstone as it stands"),
    code('''# Measure the naive design on a salary day.
#   Why: the starting point to beat.
base = capstone.evaluate(traffic.NAIVE)
# Show its results.
#   Why: failures and waits at the peak.
display(pd.DataFrame([base["salary day"]]))
# Print its cost per turn and per month.
#   Why: the cost to beat too.
print("Cost per turn:", prices.cents(base["cost per turn"]), f"· ${base['monthly']:,.0f} a month")'''),
    md("""
## Step 2 · Your design

**✏️ Exercise 1.** Set every lever. The comments say which lab measured it. Every later cell reads `DESIGN`, so
change one and run everything again.
"""),
    code('''# Your design: every lever from Labs 1-6, each line says which lab.
#   Why: every choice is written down, so the decision can be reviewed.
DESIGN = replace(traffic.DESIGNED,
    name="my design",
    routing=True,             # small / mid / reasoning by question                    Lab 2
    prefix_cache=True,        # stable instructions first, cached                      Lab 3
    summarise_history=True,   # old turns as a summary                                 Lab 3
    semantic_cache=True,      # repeated general questions, names must match           Lab 3
    single_flight=True,       # 300 identical questions, one model call                Lab 3
    fair=True,                # a queue and a budget per tenant                        Lab 1
    deployments=5,            # spread over deployments                                Lab 6
    timeout=3.0,              # seconds to wait for the first token                    Lab 6
    fallback=True,            # Provider B, then our own model                         Lab 6
    breaker=True,             # stop calling a failing provider                        Lab 6
    shedding=True)            # drop low-priority work first                           Lab 6''',
         '''# Your design: switch on the levers marked ✏️.
#   Why: every choice is written down, so the decision can be reviewed.
DESIGN = replace(traffic.DESIGNED,
    name="my design",
    routing=False,            # ✏️ small / mid / reasoning by question                  Lab 2
    prefix_cache=False,       # ✏️ stable instructions first, cached                    Lab 3
    summarise_history=False,  # ✏️ old turns as a summary                               Lab 3
    semantic_cache=False,     # ✏️ repeated general questions, names must match         Lab 3
    single_flight=False,      # ✏️ 300 identical questions, one model call              Lab 3
    fair=False,               # ✏️ a queue and a budget per tenant                      Lab 1
    deployments=1,            # ✏️ spread over deployments                              Lab 6
    timeout=30.0,             # ✏️ seconds to wait for the first token                  Lab 6
    fallback=False,           # ✏️ Provider B, then our own model                       Lab 6
    breaker=False,            # ✏️ stop calling a failing provider                      Lab 6
    shedding=False)           # ✏️ drop low-priority work first                         Lab 6'''),
    md("""
## Step 3 · Salary day

The target: **every customer chat answered, first words under 1 s for 95%**. If yours misses, the table says where:
errors → Lab 6; slow first words → Labs 3, 5 and 6.
"""),
    code('''# Measure your design on a salary day.
#   Why: the busiest, riskiest day.
mine = capstone.evaluate(DESIGN)
# Show both designs side by side.
#   Why: the case for the change.
display(pd.DataFrame([base["salary day"], mine["salary day"]]).set_index("design").T)
# Take what happened to Asha.
#   Why: one customer's experience.
a = mine["asha"]
# Print whether she got an answer, from which provider, and how fast.
#   Why: what a customer notices.
print(f"Asha: {a['status']} via {a['provider'] or '-'}, first words in {a['first words (s)']} s")
# Check the target: 99.9% answered and first words within 1 second for 95% of chats.
#   Why: the service level the bank promised.
ok = mine["salary day"]["answered"] >= 0.999 and (mine["salary day"]["first words p95 (s)"] or 99) < 1.0
# Say whether it meets the target.
#   Why: if not, change a lever and run again.
print("✅ Meets the target." if ok else "❌ Misses the target: change a lever in Step 2 and run again.")'''),
    md("## Step 4 · Price it\n\nThe simulator's *cost per answer* above is salary day only: Provider A down, "
       "failed tries and fallbacks adding model calls. Here is an average day: the cost per turn from Lab 7's waterfall."),
    code('''# Record the cost per turn and per month for both designs.
#   Why: the number finance will ask for.
rows = [{"design": d["name"], "cost per turn": prices.cents(d["cost per turn"]),
         "a month at 1M turns a day": f"${d['monthly']:,.0f}"} for d in (base, mine)]
# Show them.
#   Why: compare the bills.
display(pd.DataFrame(rows))
# Print the triage model used.
#   Why: part of what the cost depends on.
print("Triage model:", mine["triage"])
# Print how many background workers are needed.
#   Why: part of what the cost depends on.
print("Background workers:", mine["workers"])'''),
    md("""
## Step 5 · The one-page summary

**✏️ Exercise 2.** Write your recommendation in one or two sentences: what you'd build, what it costs, and the main
risk. Then save the design for the end-to-end build.
"""),
    code('''# Your recommendation: what to build, what it costs, and the main risk.
#   Why: the capstone ends in a decision someone can act on.
RECOMMENDATION = ("Build the designed HelpDesk: routing, prefix and semantic caching, five deployments, a 3 s "
                  "timeout, a circuit breaker and Provider B as fallback. It answers every chat on salary day with "
                  "Provider A down, for about a quarter of today's cost per turn; the main risk is a wrong cached "
                  "answer, so caching stays strict and personal questions are never cached.")''',
         '''# Your recommendation: what to build, what it costs, and the main risk.
#   Why: the capstone ends in a decision someone can act on.
RECOMMENDATION = ""     # ✏️ what you'd build, what it costs, the main risk'''),
    code('''# Show the one-page summary.
#   Why: one page a manager can read and sign off.
display(Markdown(capstone.summary(mine, base, RECOMMENDATION)))
# Save your design to a file.
#   Why: the next track builds on it.
path = capstone.save(mine)
# Print where it was saved.
#   Why: so you can find it.
print("Saved", path, "for the end-to-end build.")'''),
    md("""
## What's next

You've now built HelpDesk three times: the model and the prompt (LLM track), the right policy and its citation (RAG
track), and the system that serves a million chats a day (this track). The **end-to-end build** puts the three
together, reading `helpdesk_design.json` for its settings.
"""),
]
