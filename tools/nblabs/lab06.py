"""Lab 6 · Survive failure: provider rate limits (19), timeouts (20), circuit breakers (21), model fallbacks (22),
load shedding (23)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "06_survive_failure"

CELLS = [
    md(f"""
# Lab 6 · Survive failure

{colab_badge(NAME)}

**Time:** about 60 minutes · **Level:** intermediate · **Runs:** free, no key needed (each simulation takes about a
second)

At 09:00 on salary day, Provider A's mid model **accepts requests and never answers**. A provider that hangs is worse
than one that fails: every customer waits before finding out. This lab adds one safety net at a time and watches
customer chats in the simulator from Lab 0.
"""),
    concept_header(6),
    md("## Setup"),
    code(SETUP),
    code('''from sdlab import checks, resilience, traffic
# What: Load the course helpers: checks, resilience tools and the traffic simulator. Why: providers fail and get busy; the service must keep answering anyway.'''),
    md(f"""
## Part A · Too much for one deployment {concept_tag(19)}

Providers cap tokens per minute per deployment (here 2 M). Without routing, every salary-day request goes to the mid
model: about 10.4 M tokens a minute at the peak.
"""),
    code('''display(pd.DataFrame(resilience.rate_limits()))
# What: Show each provider's rate limits and how close the peak comes to them. Why: hitting a limit at 09:00 means refused customers.'''),
    md("""
Over the limit, the provider refuses with **429 Too Many Requests**. Spreading over five deployments (or regions, or
keys) almost covers the peak; routing (Lab 2) and caching (Lab 3) cover the rest.

## Part B · One safety net at a time """ + concept_tag(20, 22, 21, 23) + """

Labs 1-5 are in place (routing, caches, budgets). Now Provider A hangs from 09:00:
"""),
    code('''ladder = pd.DataFrame(resilience.ladder())
# What: Build the fallback ladder: what to try when each step fails. Why: a planned order of fallbacks beats an outage.
display(ladder)   # What: Show it. Why: everyone can see what happens when a provider goes down.'''),
    md("""
Read it row by row:

1. **No safety nets.** One deployment, wait 30 s: a third of chats fail, and the 99th percentile waits 29 s.
2. **+ 5 deployments.** Fewer 429s, but the chats sent to Provider A still hang for 30 s before an error.
3. **+ a 3 s timeout** (20). Same failures, found out in 3 s instead of 30.
4. **+ fall back to Provider B** (22). Everyone is answered, but the 95th percentile is 3.7 s: each chat sent to A
   waits 3 s first.
5. **+ circuit breaker** (21). After 5 failures in a row the breaker *opens* and A isn't called at all; 95th
   percentile 0.9 s, under the target.
6. **+ load shedding** (23). When the queue is long, low-priority work (suggested replies, summaries) is dropped or
   deferred first. Customer chats are unchanged; 212 background jobs are shed, and model calls drop.

The breaker on salary day: open within 5 seconds, tested every 30 s (half-open), and opened again while A is down.
"""),
    code('''display(pd.DataFrame(traffic.breaker_log(traffic.simulate(traffic.DESIGNED))[:6]))
# What: Show the first 6 times the circuit breaker opened or closed in the simulated day. Why: see it stop calls to a failing provider and try again later.'''),
    md(f"""
## Part C · How long to wait? {concept_tag(20)}

With a fallback but no breaker: a long timeout makes customers wait; a very short one also abandons healthy calls
that were just slow (Provider B sometimes takes over 0.7 s to start), so some chats fail.
"""),
    code('''display(pd.DataFrame(resilience.timeouts()))
# What: Show the timeout set for each step. Why: without timeouts, one slow provider holds every request hostage.'''),
    md(f"""
Pick the timeout from the healthy provider's own 99th percentile, plus a margin; let the breaker do the rest.

## Part D · Build the breaker's rule {concept_tag(21)}

**✏️ Exercise 1.** Write `should_open(recent, fails=5)`. `recent` is the list of calls so far (`True` = worked,
`False` = failed). Look only at the last 10; open when the failures among them reach `fails`.
"""),
    code('''def should_open(recent, fails=5):
    # What: Define when the circuit breaker should open. Why: stop sending customers to a provider that keeps failing.
    return list(recent[-10:]).count(False) >= fails
    # What: Open if at least 5 of the last 10 calls failed. Why: a few failures are normal; a run of them means it's down.

should_open = checks.check_should_open(should_open)   # What: Check your function. Why: the example below depends on it.
print(should_open([True] * 6 + [False] * 5))
# What: Try it on 6 successes then 5 failures. Why: 5 recent failures should open it.''',
         '''def should_open(recent, fails=5):
    # What: Define when the circuit breaker should open. Why: stop sending customers to a provider that keeps failing.
    raise NotImplementedError   # ✏️ failures among the last 10 calls >= fails
    # What: Your turn: decide whether to open the breaker. Why: stop sending customers to a provider that keeps failing.

should_open = checks.check_should_open(should_open)   # What: Check your function. Why: the example below depends on it.
print(should_open([True] * 6 + [False] * 5))
# What: Try it on 6 successes then 5 failures. Why: 5 recent failures should open it.'''),
    md("The course's breaker by hand: one call a second, 4 seconds to cool down, then a single trial call."),
    code('''display(pd.DataFrame(resilience.breaker_demo()))
# What: Show the breaker step by step: closed, open, then testing again. Why: see how it recovers on its own when the provider comes back.'''),
    *playground("🛟 6 · Survive failure", "Type your own sequence of ok/fail and compare timeouts."),
    md("""
## Questions to take back
1. If our main provider hung right now, how long would a customer wait before seeing anything?
2. Do we have a second provider (or our own model) we've actually tested as a fallback?
3. Which of our requests could we drop or delay at the peak without customers noticing?
"""),
    *quick_check(6),
]
