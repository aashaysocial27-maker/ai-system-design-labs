"""Lab 8 · Find the slow step: latency waterfall (28), latency budgets (29), parallel calls (30), constrained
generation (31), context compression (32), prompt optimisation for speed (33)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "08_find_the_slow_step"

CELLS = [
    md(f"""
# Lab 8 · Find the slow step

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** intermediate · **Runs:** free, no key needed

Asha's answer is right, safe and cheap enough. It's also **slow**: 9 seconds for 1 in 20 customers. The product team
promises the whole answer within 3 s for half of customers (p50), 4.5 s for 95 % (p95), and the first words within
2 s. This lab finds **where the seconds go** and tries one lever at a time, measuring each.

Rule of the lab: **measure first, then change one thing.** A guess about the slow step is usually wrong.
"""),
    concept_header(8),
    md("## Setup"),
    code(SETUP),
    code('''from sdlab import checks, latency
# What: Load the course helpers: checks and the latency simulator. Why: we time one request step by step.'''),
    md(f"""
## Part A · The waterfall {concept_tag(28)}

One request, every step on one timeline, like a trace (Evals Lab 6). As built, each step waits for the one before it.
"""),
    code('''display(pd.DataFrame(latency.waterfall(latency.AS_BUILT)))
# What: Show each step's start, length and end, with a bar. Why: you can see at a glance which bar is longest.
print(latency.totals(latency.AS_BUILT))
# What: Print when the first words appear and when the whole answer is done. Why: the two numbers users feel.'''),
    md("""
Ten steps. Nine are under half a second. One, **writing the answer (decode)**, takes 4.4 s: two thirds of the total.

The model writes one token at a time, about 80 tokens a second for our mid model (Lab 4). Reading the prompt is far
faster: about 15,000 tokens a second, because all prompt tokens are read at once.

**✏️ Exercise 1.** Write `decode_seconds(tokens, tokens_per_second)`: how long the model takes to write the answer.
"""),
    code('''def decode_seconds(tokens, tokens_per_second):
    # What: Define the writing time for an answer. Why: output length sets most of the wait.
    return tokens / tokens_per_second
    # What: Tokens divided by tokens a second. Why: the model writes them one after another.

decode_seconds = checks.check_decode_seconds(decode_seconds)   # What: Check your function. Why: the table below uses it.
for n in [60, 130, 350, 600]:
    # What: Try four answer lengths. Why: see how the wait grows with length.
    print(f"{n:4} output tokens → {decode_seconds(n, latency.DECODE_TPS):.2f} s of writing")
    # What: Print the writing time for each length. Why: a 350-token answer alone breaks the 3-second promise.''',
         '''def decode_seconds(tokens, tokens_per_second):
    # What: Define the writing time for an answer. Why: output length sets most of the wait.
    raise NotImplementedError   # ✏️ tokens ÷ tokens a second
    # What: Your turn: work out the writing time. Why: output length sets most of the wait.

decode_seconds = checks.check_decode_seconds(decode_seconds)   # What: Check your function. Why: the table below uses it.
for n in [60, 130, 350, 600]:
    # What: Try four answer lengths. Why: see how the wait grows with length.
    print(f"{n:4} output tokens → {decode_seconds(n, latency.DECODE_TPS):.2f} s of writing")
    # What: Print the writing time for each length. Why: a 350-token answer alone breaks the 3-second promise.'''),
    md("""
### The critical path

The **critical path** is the chain of steps that sets the total. Speeding up a step that isn't on it changes nothing.
As built, every step is on it, because every step waits for the one before.
"""),
    code('''print(latency.critical_path(latency.AS_BUILT))
# What: Print the chain of steps that sets the total. Why: only these steps are worth speeding up.'''),
    md(f"""
## Part B · A budget for every step {concept_tag(29)}

"4.5 seconds" belongs to no one. Split it into a **budget per step**, each owned by a team, and check every step
against it. This is how the search team knows 0.15 s is their number, and how you know who to call.
"""),
    code('''display(pd.DataFrame(latency.budget_check(latency.AS_BUILT)))
# What: Compare each step's time with its budget. Why: a step over budget has an owner to fix it.
print(f"Budgets add up to {sum(latency.BUDGET.values()):.2f} s")
# What: Print the sum of the budgets. Why: it must fit inside the promise, with room for bad days.'''),
    md("""
Only two steps are over: decode, by 2.67 s, and the prompt read, by 0.01 s. Everyone else is on budget. So shaving
the search from 0.15 to 0.10 s would be wasted work; the fix is in what we ask the model to write.

### Averages hide the bad days

The queue at the provider and the core-banking lookup vary from request to request. We run 2,000 requests with
random delays and read the **p50** (half are faster) and **p95** (19 in 20 are faster).
"""),
    code('''print(latency.percentiles(latency.AS_BUILT))
# What: Simulate 2,000 requests and print p50 and p95. Why: promises are made on p95, not on one lucky run.'''),
    md(f"""
## Part C · Don't wait for what you don't need {concept_tag(30)}

The input guardrail, the question rewrite and the account lookup need nothing from each other. Run them **at the
same time**. The output guardrail can check each sentence as it streams (Lab 5), so only the last sentence waits.
"""),
    code('''print(latency.TRUE_DEPS)
# What: Print what each step really needs before it can start. Why: anything not listed can run in parallel.
display(pd.DataFrame(latency.waterfall(latency.PARALLEL)))
# What: Show the new waterfall. Why: three bars now overlap at the start.
print(latency.critical_path(latency.PARALLEL))
# What: Print the new critical path. Why: the guardrail and the lookup have left it.'''),
    md("""
**✏️ Exercise 2.** Write `finish_time(takes, needs)`. `takes` maps each step to its seconds; `needs` maps each step to
the steps it waits for. Steps are listed so that each comes after what it needs. A step starts when everything it
needs has ended; return when the last step ends.
"""),
    code('''def finish_time(takes, needs):
    # What: Define the total time for steps that may run in parallel. Why: the waterfall is built on this rule.
    end = {}
    # What: Keep when each step ends. Why: later steps start from these.
    for step in takes:
        # What: Go through the steps in order. Why: what a step needs is always worked out first.
        start = max((end[d] for d in needs[step]), default=0.0)
        # What: Start when the last needed step ends, or at 0. Why: a step can't start before its inputs exist.
        end[step] = start + takes[step]
        # What: End = start + length. Why: the step runs for its whole length.
    return max(end.values())
    # What: The latest end. Why: the request is done when its last step is.

finish_time = checks.check_finish_time(finish_time)   # What: Check your function. Why: the comparison below uses it.
for r in [latency.AS_BUILT, latency.PARALLEL]:
    # What: Compare the two designs. Why: same steps, different waiting rules.
    print(f"{r.label:18} {finish_time(latency.durations(r), latency.deps(r)):.2f} s")
    # What: Print each design's total. Why: parallel calls save time without changing a single step.''',
         '''def finish_time(takes, needs):
    # What: Define the total time for steps that may run in parallel. Why: the waterfall is built on this rule.
    raise NotImplementedError   # ✏️ for each step: start = latest end of what it needs (or 0); end = start + takes
    # What: Your turn: work out when the last step ends. Why: the waterfall is built on this rule.

finish_time = checks.check_finish_time(finish_time)   # What: Check your function. Why: the comparison below uses it.
for r in [latency.AS_BUILT, latency.PARALLEL]:
    # What: Compare the two designs. Why: same steps, different waiting rules.
    print(f"{r.label:18} {finish_time(latency.durations(r), latency.deps(r)):.2f} s")
    # What: Print each design's total. Why: parallel calls save time without changing a single step.'''),
    md("""
6.62 → 5.72 s, and the first words now arrive at 1.3 s. Free, and it costs nothing. But decode is still 4.4 s, so
the promise is still broken.

## Part D · Ask for less writing """ + concept_tag(31) + """

The answer is 350 tokens of friendly paragraphs; the useful part is in the third. **Constrained generation** asks
for a short, structured answer (LLM structured outputs): the fact, the next step, whether a person is needed.
"""),
    code('''for style, text in latency.CONSTRAINED_EXAMPLE.items():
    # What: Show the same answer in both styles. Why: the short one says everything Asha needs.
    print(f"{style}:\\n  {text}\\n")
    # What: Print each version. Why: compare length and usefulness.
display(pd.DataFrame(latency.decode_curve()))
# What: Show writing time for different answer lengths. Why: every token cut is about 12 ms saved.'''),
    md("""
Check that shorter isn't worse: run the same test set and metrics as before (Evals Lab 10) on the constrained
answers. A faster wrong answer is not a win.

## Part E · Send less, cache more """ + concept_tag(32) + " " + concept_tag(33) + """

**Context compression** sends fewer input tokens: summarise old turns, send only the policy section that answers
(RAG parent-child). **Prompt optimisation** trims the instructions and puts the stable part first, so the cache
covers it (LLM prompt caching).
"""),
    code('''display(pd.DataFrame(latency.compression_table()))
# What: Show what each part of the prompt shrinks to. Why: history and policy text are where tokens pile up.
display(pd.DataFrame(latency.PROMPT_OPTIMISATION, columns=["change", "effect"]))
# What: Show the prompt changes and what each does. Why: a shorter, cache-friendly prompt is faster and cheaper.'''),
    md("""
Reading a token takes about 0.07 ms; writing one, about 12 ms. So these two levers save little time but a lot of
**money**. Expect that: not every lever is a speed lever.

## Part F · Every lever, measured

Each row adds one lever to the one before, and runs 2,000 requests.
"""),
    code('''levers = pd.DataFrame(latency.levers())
# What: Measure every version, one lever added at a time. Why: see which lever moved which number.
display(levers)
# What: Show the table. Why: p95, first words and cost side by side.
print(latency.summary())
# What: Print the before-and-after summary. Why: the line for the steering meeting.'''),
    md("""
- **Parallel calls** fixed the first words (2.6 → 1.8 s p95).
- **Constrained generation** did most of the work on the whole answer (8.1 → 4.0 s p95) and cut cost by a quarter.
- **Compression** is what finally meets every target (p50 under 3 s), and halves the input cost.
- **Prompt optimisation** saves little time but about $60,000 a month.

From 9.0 to 3.8 s at p95, and about $262,000 a month less at a million answers a day.
"""),
    *playground("⏱️ 8 · Find the slow step", "Turn each lever on and off, change the answer length and watch p95."),
    md("""
## Questions to take back
1. Do we have a waterfall (trace) for one real request? Which step is longest?
2. Who owns each step's budget, and does the sum fit the promise?
3. How long are our answers in tokens, and does every token help the customer?
"""),
    *quick_check(8),
]
