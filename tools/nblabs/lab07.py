"""Lab 7 · Scale & spend: async job pipelines (10), batch inference (27), GPU vs API cost (26), cost
optimization (13)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "07_scale_and_spend"

CELLS = [
    md(f"""
# Lab 7 · Scale & spend

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** beginner to intermediate · **Runs:** free, no key needed

Asha has her answer. Three more things must happen (open dispute DR-4471, write a summary for staff, send her an
SMS), and tonight 200,000 conversations need a quality summary. This lab decides **what can wait**, **where models
run**, and **what each chat turn costs**, one lever at a time.
"""),
    concept_header(7),
    md("## Setup"),
    code(SETUP),
    code('''# Load the course helpers: checks, prices and spending tools.
#   Why: the design must be affordable as well as fast and reliable.
from sdlab import checks, prices, spend'''),
    md(f"""
## Part A · Reply first, then do the work {concept_tag(10)}

In line, Asha waits for all three jobs. In a **queue**, she gets her reply at once and workers do the rest, retrying
on failure. Here a worker crashes after opening the dispute, before marking the job done, so the job runs again.
"""),
    code('''# Try three ways of handling slow jobs: inline, in the background, and in the background with an idempotency key.
#   Why: slow work shouldn't block the reply, and a retry mustn't do it twice.
for asynchronous, idempotent in [(False, False), (True, False), (True, True)]:
    # Run the simulation.
    #   Why: see what each way does.
    j = spend.jobs(asynchronous, idempotent)
    # Print when Asha sees her reply, and how many disputes were opened.
    #   Why: retries without a key open duplicate disputes for the same customer.
    print(f"{j['mode']:15} idempotency key: {'yes' if idempotent else 'no ':3}  Asha's reply at "
          f"{j['Asha sees her reply at (s)']} s  disputes opened: {j['disputes opened']}")
# Show the job log for the best way.
#   Why: see each job run once.
display(pd.DataFrame(spend.jobs(True, True)["log"]))'''),
    md("""
Without an **idempotency key** (one per customer and transaction), the retry opens a second dispute. With it, the
retry finds the dispute already open and does nothing.

How many workers? Little's law again (Lab 0): jobs in progress = jobs a second × seconds each, at the peak, with
headroom.
"""),
    code('''# Print how many background workers are needed.
#   Why: enough to keep up at the peak without paying for idle ones.
print(spend.workers_needed())'''),
    md(f"""
## Part B · Tonight's 200,000 summaries {concept_tag(27)}

Not urgent, so don't spend peak capacity on them. **Batch inference** costs half and is usually done by morning.
"""),
    code('''# Show the saving from sending non-urgent work in batches.
#   Why: providers charge less for work that can wait hours.
display(pd.DataFrame(spend.batch()))'''),
    md(f"""
## Part C · Rent per token, or run it yourself? {concept_tag(26)}

The triage model classifies every message (about 700 tokens in, 10 out). On a small API model that's a per-token
bill; on two of our own GPUs ($2.10 an hour each) it's a fixed rent.
"""),
    code('''# Compare renting GPUs with paying a provider per call.
#   Why: a big cost decision for any AI service.
display(pd.DataFrame([spend.gpu_vs_api()]))
# Show the costs at different volumes.
#   Why: own GPUs only pay off at high, steady volume.
display(pd.DataFrame(spend.gpu_api_curve()))'''),
    md("""
**✏️ Exercise 1.** Write `breakeven(gpu_month, api_cost_per_message)`: the messages a day at which the API's monthly
bill equals the GPUs' monthly rent (30 days a month).
"""),
    code('''# Define the break-even volume between own GPUs and an API.
#   Why: the number that settles the build-or-buy decision.
def breakeven(gpu_month, api_cost_per_message):
    # Monthly GPU rent divided by cost per message, divided by 30 days.
    #   Why: messages a day where both cost the same.
    return gpu_month / api_cost_per_message / 30

# Check your function.
#   Why: the result below depends on it.
breakeven = checks.check_breakeven(breakeven)
# Get the GPU and API costs.
#   Why: the inputs to the break-even.
g = spend.gpu_vs_api()
# Work out the API cost per message at a million a day.
#   Why: the price of one message.
per_msg = g["API a month"] / (1_000_000 * 30)
# Print the break-even volume.
#   Why: below it, the API is cheaper.
print(f"Break-even: {breakeven(g['own GPUs a month'], per_msg):,.0f} messages a day")''',
         '''# Define the break-even volume between own GPUs and an API.
#   Why: the number that settles the build-or-buy decision.
def breakeven(gpu_month, api_cost_per_message):
    # Your turn: work out the break-even volume.
    #   Why: the number that settles the build-or-buy decision.
    raise NotImplementedError   # ✏️ GPU rent a month ÷ cost per message ÷ 30

# Check your function.
#   Why: the result below depends on it.
breakeven = checks.check_breakeven(breakeven)
# Get the GPU and API costs.
#   Why: the inputs to the break-even.
g = spend.gpu_vs_api()
# Work out the API cost per message at a million a day.
#   Why: the price of one message.
per_msg = g["API a month"] / (1_000_000 * 30)
# Print the break-even volume.
#   Why: below it, the API is cheaper.
print(f"Break-even: {breakeven(g['own GPUs a month'], per_msg):,.0f} messages a day")'''),
    md("""
Above about 540,000 messages a day our own GPUs are cheaper, *if* someone runs them well: monitoring, upgrades and a
fallback (Lab 6) when they fail. Below it, the API's pay-as-you-go wins, and it scales to zero at night.

## Part D · The bill, one lever at a time """ + concept_tag(13) + """

Average cost of a chat turn, adding each lever from this track. The last column is the earlier concept each lever
builds on.
"""),
    code('''# Show a waterfall of how each choice cuts the monthly bill.
#   Why: shows which decisions save the most.
display(pd.DataFrame(spend.waterfall()))'''),
    md("""
From 1.65¢ to about 0.37¢ a turn: roughly $494,000 → $110,000 a month at a million turns a day.

The decks end at **0.70¢**; this simulator reaches 0.37¢ because it assumes a stronger history summary and more cache
hits. Don't trust either number for your own system; trust the **order**: route first, then cache the fixed prefix,
then trim the prompt, then cache answers. Each lever's saving depends on the ones before it.
"""),
    *playground("📈 7 · Scale & spend", "Turn queueing and idempotency on and off; change the triage volume."),
    md("""
## Questions to take back
1. What do our users wait for that could happen after the reply?
2. Can every job we retry run twice safely? Where are our idempotency keys?
3. What's our cost per turn today, and which lever would cut it most?
"""),
    *quick_check(7),
]
