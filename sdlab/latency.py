"""Step 8 · Find the slow step: latency waterfall (SD 28), latency budgets (29), parallel calls (30), constrained
generation (31), context compression (32), prompt optimisation for speed (33).

    from sdlab import latency
    latency.waterfall(latency.AS_BUILT)        # every step of Asha's request: when it starts, when it ends
    latency.critical_path(latency.PARALLEL)    # the chain of steps that sets the total
    latency.budget_check(latency.AS_BUILT)     # which steps are over their share of the 3 s target
    latency.levers()                           # apply each lever in turn: p50 and p95, first words, cost
    latency.percentiles(latency.AS_BUILT)      # p50 and p95 from 2,000 simulated requests

Times are the decks' illustrative numbers (Lab 5's 0.6 s first-token budget is the same model). ExampleBank, Asha
and every number are invented for teaching: they show the direction and size of each effect, not a benchmark.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

from . import prices, stream

DECODE_TPS = 80            # output tokens a second for the mid model (serve.py: ≈ 80 tokens/s)
PREFILL_TPS = 15_000       # prompt tokens read a second (Lab 5)
TARGET_P50 = 3.0           # the product's promise: the whole answer within 3 s for a typical request,
TARGET_P95 = 4.5           # within 4.5 s for 95 % of requests,
TARGET_FIRST = 2.0         # and the first words within 2 s for 95 %


@dataclass(frozen=True)
class Request:
    """One version of how Asha's request is handled. Times in seconds; tokens per request."""
    label: str = "as built"
    parallel: bool = False                 # 30 · run independent steps at the same time
    output_tokens: int = 350               # 31 · a free-text reply; constrained: a short structured one
    history_tokens: int = 1200             # 32 · the whole conversation so far
    policy_tokens: int = 600               # 32 · the whole policy section
    instructions_tokens: int = 3000        # 33 · the system prompt
    cached_tokens: int = 2400              # 33 · how much of the start of the prompt the cache can reuse
    question_tokens: int = 40
    steps: dict = field(default_factory=lambda: {
        # name: (seconds, depends on, as built: runs after)
        "network + gateway": 0.07,
        "input guardrail (small model)": 0.30,
        "rewrite the question (small model)": 0.40,
        "search the policies": 0.15,
        "rerank": 0.25,
        "look up the account (core banking)": 0.35,
        "queue at the provider": round(stream.queue_wait(0.8), 3),
        "output guardrail": 0.30,
    })

    def input_tokens(self) -> int:
        return self.instructions_tokens + self.history_tokens + self.policy_tokens + self.question_tokens

    def fresh_tokens(self) -> int:
        return max(self.input_tokens() - self.cached_tokens, 0)


# What can run at the same time: the guardrail, the rewrite and the account lookup each need only the request.
TRUE_DEPS = {
    "network + gateway": [],
    "input guardrail (small model)": ["network + gateway"],
    "rewrite the question (small model)": ["network + gateway"],
    "search the policies": ["rewrite the question (small model)"],
    "rerank": ["search the policies"],
    "look up the account (core banking)": ["network + gateway"],
    "queue at the provider": ["input guardrail (small model)", "rerank", "look up the account (core banking)"],
    "read the prompt (prefill)": ["queue at the provider"],
    "write the answer (decode)": ["read the prompt (prefill)"],
    "output guardrail": ["write the answer (decode)"],
}
ORDER = list(TRUE_DEPS)

AS_BUILT = Request()
PARALLEL = replace(AS_BUILT, label="+ parallel calls", parallel=True)
CONSTRAINED = replace(PARALLEL, label="+ constrained generation", output_tokens=130)
COMPRESSED = replace(CONSTRAINED, label="+ context compression", history_tokens=300, policy_tokens=350)
OPTIMISED = replace(COMPRESSED, label="+ prompt optimisation", instructions_tokens=1800, cached_tokens=1800)
VERSIONS = [AS_BUILT, PARALLEL, CONSTRAINED, COMPRESSED, OPTIMISED]


def durations(r: Request) -> dict:
    """Seconds for every step, the model's two steps worked out from the tokens."""
    d = dict(r.steps)
    d["read the prompt (prefill)"] = round(r.fresh_tokens() / PREFILL_TPS, 3)
    d["write the answer (decode)"] = round(r.output_tokens / DECODE_TPS, 3)
    if r.parallel:   # the output guardrail checks each sentence as it streams: only the last one waits
        d["output guardrail"] = 0.05
    return {k: d[k] for k in ORDER}


def deps(r: Request) -> dict:
    """As built, every step waits for the one before it. In parallel, a step waits only for what it needs."""
    if r.parallel:
        return TRUE_DEPS
    return {k: ([ORDER[i - 1]] if i else []) for i, k in enumerate(ORDER)}


def schedule(dur: dict, dep: dict) -> dict:
    """Start and end of each step: a step starts when everything it depends on has ended."""
    end, start = {}, {}
    for k in ORDER:
        start[k] = max((end[d] for d in dep[k]), default=0.0)
        end[k] = start[k] + dur[k]
    return {k: (start[k], end[k]) for k in ORDER}


def waterfall(r: Request = AS_BUILT) -> list[dict]:
    """Concept 28: each step's start, length and end, and a text bar to read it like a trace (Evals Lab 6)."""
    dur = durations(r)
    sch = schedule(dur, deps(r))
    total = max(e for _, e in sch.values())
    scale = 48 / max(total, 1e-9)
    rows = []
    for k in ORDER:
        s, e = sch[k]
        bar = "·" * int(round(s * scale)) + "█" * max(1, int(round((e - s) * scale)))
        rows.append({"step": k, "starts at (s)": round(s, 2), "takes (s)": round(e - s, 2), "ends at (s)": round(e, 2),
                     "timeline": bar})
    return rows


def critical_path(r: Request = AS_BUILT) -> dict:
    """The chain of steps that sets the total: speeding up anything else changes nothing."""
    dur = durations(r)
    dep = deps(r)
    sch = schedule(dur, dep)
    k = ORDER[-1]
    path = [k]
    while dep[k]:
        k = max(dep[k], key=lambda d: sch[d][1])
        path.append(k)
    return {"path": list(reversed(path)), "total (s)": round(sch[ORDER[-1]][1], 2),
            "first words at (s)": round(sch["read the prompt (prefill)"][1], 2)}


def totals(r: Request) -> dict:
    sch = schedule(durations(r), deps(r))
    return {"first words (s)": round(sch["read the prompt (prefill)"][1], 2), "whole answer (s)": round(sch[ORDER[-1]][1], 2)}


# ------------------------------------------------------------------ 29 · Latency budgets
BUDGET = {  # each step's typical time budget (seconds), agreed with the team that owns the step
    "network + gateway": 0.10, "input guardrail (small model)": 0.30, "rewrite the question (small model)": 0.40,
    "search the policies": 0.15, "rerank": 0.25, "look up the account (core banking)": 0.35,
    "queue at the provider": 0.30, "read the prompt (prefill)": 0.15, "write the answer (decode)": 1.70,
    "output guardrail": 0.30,
}


def budget_check(r: Request = AS_BUILT) -> list[dict]:
    """Concept 29: every step against its budget. Over-budget steps are the ones to fix, and their owners know it.
    The budgets add up to 4 s: run one after another, even a request where every step is on budget misses the 3 s
    promise. Budgets say who must get faster; the critical path says whether it helps."""
    dur = durations(r)
    return [{"step": k, "budget (s)": BUDGET[k], "takes (s)": round(dur[k], 2),
             "over by (s)": round(max(dur[k] - BUDGET[k], 0), 2), "ok": dur[k] <= BUDGET[k] + 1e-9} for k in ORDER]


# ------------------------------------------------------------------ p50 and p95
JITTER = {"queue at the provider": 0.6, "look up the account (core banking)": 0.4}   # these vary most


def percentiles(r: Request = AS_BUILT, n: int = 2000, seed: int = 8) -> dict:
    """2,000 simulated requests: each step's time varies (log-normal; the queue and the bank API vary most).
    Returns p50 and p95 of the first words and the whole answer."""
    rng = random.Random(seed)
    base, dep = durations(r), deps(r)
    first, whole = [], []
    for _ in range(n):
        dur = {k: v * rng.lognormvariate(0, JITTER.get(k, 0.25)) for k, v in base.items()}
        sch = schedule(dur, dep)
        first.append(sch["read the prompt (prefill)"][1])
        whole.append(sch[ORDER[-1]][1])
    first.sort()
    whole.sort()

    def q(xs, p):
        return round(xs[int(p * (len(xs) - 1))], 2)
    return {"first words p50": q(first, 0.5), "first words p95": q(first, 0.95), "whole p50": q(whole, 0.5),
            "whole p95": q(whole, 0.95)}


# ------------------------------------------------------------------ 31, 32, 33 and the levers together
def cost(r: Request) -> float:
    """USD for the main model call (mid model): fresh input, cached input at 10 %, output."""
    return prices.turn_cost("mid", fresh=r.fresh_tokens(), cached=min(r.cached_tokens, r.input_tokens()),
                            out=r.output_tokens)


def levers(versions=VERSIONS) -> list[dict]:
    """Apply each lever on top of the last: what it does to the first words, the whole answer (p50 and p95), the
    tokens and the cost. The lever that matters most is the one on the critical path."""
    rows = []
    for r in versions:
        p = percentiles(r)
        rows.append({"version": r.label, "input tokens": r.input_tokens(), "fresh input": r.fresh_tokens(),
                     "output tokens": r.output_tokens, "first words p95 (s)": p["first words p95"],
                     "whole p50 (s)": p["whole p50"], "whole p95 (s)": p["whole p95"],
                     "meets targets": (p["whole p50"] <= TARGET_P50 and p["whole p95"] <= TARGET_P95
                                       and p["first words p95"] <= TARGET_FIRST), "¢ per answer": round(cost(r) * 100, 3),
                     "$ a month at 1M a day": round(prices.monthly(cost(r)))})
    return rows


def decode_curve(tokens=(60, 130, 250, 350, 600)) -> list[dict]:
    """Concept 31: the answer is written one token at a time, so output length sets most of the wait."""
    return [{"output tokens": t, "writing time (s)": round(t / DECODE_TPS, 2),
             "share of the as-built total": f"{(t / DECODE_TPS) / totals(replace(AS_BUILT, output_tokens=t))['whole answer (s)']:.0%}"}
            for t in tokens]


CONSTRAINED_EXAMPLE = {
    "free text (350 tokens)": "Hi Asha, thank you so much for reaching out, and I'm really sorry to hear about the "
                              "double charge on your PowerCo bill ... (four friendly paragraphs, the answer is in the third)",
    "constrained (≈ 130 tokens)": '{"answer": "PowerCo took ₹2,340 twice. We opened dispute DR-4471; the duplicate '
                                  'is reversed within 5 working days.", "next_step": "SMS when done", '
                                  '"needs_human": false}',
}

COMPRESSION = [  # (what goes in the prompt, as built, compressed, how)
    ("instructions", 3000, 3000, "kept (trimmed in the next lever)"),
    ("conversation history", 1200, 300, "older turns summarised into 2 lines; the last turn kept word for word"),
    ("policy text", 600, 350, "only the section that answers (RAG parent-child), not the whole policy"),
    ("question", 40, 40, "kept"),
]


def compression_table() -> list[dict]:
    """Concept 32: fewer input tokens. Faster to read, cheaper, and often better: less to get distracted by."""
    return [{"part": p, "as built": a, "compressed": c, "saved": a - c, "how": how} for p, a, c, how in COMPRESSION]


PROMPT_OPTIMISATION = [  # (change, effect)
    ("Cut instructions from 3,000 to 1,800 tokens", "remove repeated rules and examples the model no longer needs; "
                                                     "re-run the test set to prove nothing broke"),
    ("Put the stable part first, the changing part last", "the whole instruction block becomes a cacheable prefix "
                                                          "(LLM concept 11), read at a tenth of the price"),
    ("Ask for the answer first, reasons only if needed", "fewer output tokens before the useful part"),
    ("Use the small model for the rewrite and the guardrail", "already done: those steps are 0.3-0.4 s, not 1 s"),
]


def summary() -> dict:
    """The headline: as built vs all levers."""
    a, b = levers([AS_BUILT, OPTIMISED])
    return {"as built p95 (s)": a["whole p95 (s)"], "with every lever p95 (s)": b["whole p95 (s)"],
            "as built first words p95 (s)": a["first words p95 (s)"],
            "with every lever first words p95 (s)": b["first words p95 (s)"],
            "cost saved a month ($)": a["$ a month at 1M a day"] - b["$ a month at 1M a day"]}
