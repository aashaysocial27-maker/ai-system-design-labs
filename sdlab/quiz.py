"""Three quick questions per lab (0 = the bridge), checked in the notebook; answers with explanations are in
docs/quiz_answers.md (built from this file by tools/build_notebooks.py).

    from sdlab import quiz
    quiz.show(1)
    quiz.check(1, "c a b")
"""
from __future__ import annotations

import random

QUIZ = {
    0: [
        ("35 chat turns arrive a second and each reply takes about 4 s. How many are in progress at once?",
         ["140 (35 × 4, Little's law)", "35", "9", "It depends on the model only"], "a",
         "Arrivals per second × seconds each: that's what you size servers, slots and rate limits for."),
        ("The naive design answered no customer chats at 09:00 on salary day. What failed first?",
         ["The prompt was too long", "One deployment's rate limit, and a provider that hung for 30 s with no plan B",
          "The RAG search", "The CDN"], "b",
         "Demand was about 10 M tokens a minute against a 2 M limit, and Provider A accepted requests and never "
         "answered."),
        ("Which earlier concept does almost every cost number in this track rest on?",
         ["LLM 12, token pricing: cost is tokens × price", "RAG 21, nDCG", "LLM 5, temperature", "RAG 20, GraphRAG"],
         "a", "Routing, caching and shorter prompts all work by changing tokens or their price."),
    ],
    1: [
        ("What should a CDN serve for the chat screen?",
         ["Everything, including Asha's messages", "Files that never change (scripts, styles, fonts, logo)",
          "Only the model's answers", "Nothing: CDNs are for video"], "b",
         "Personal, changing data still comes from the data centre; static files come from an edge server nearby."),
        ("Without health checks, why does 'least connections' send almost everything to a dead server?",
         ["It picks servers at random", "The dead server fails requests instantly, so it always looks least busy",
          "Dead servers have more capacity", "It doesn't: health checks don't matter"], "b",
         "A 'black hole' server: fast failure looks like spare capacity. Health checks take it out of the pool."),
        ("Business banking starts 3,000 summaries at 09:00. What keeps Asha's chat fast?",
         ["A bigger model", "Per-tenant fair queuing and token budgets (SD 11, 5)", "Turning off the CDN",
          "Longer timeouts"], "b",
         "In one shared line Retail waited over a minute; with a line and a share per tenant, under 0.1 s."),
    ],
    2: [
        ("What does an LLM gateway give you that calling providers directly doesn't?",
         ["Better answers", "One place for aliases, keys, tenant budgets, logs and failover",
          "Free tokens", "A smaller context window"], "b",
         "Apps ask for 'helpdesk-chat'; the gateway decides which provider and key, and records every call."),
        ("On ExampleBank's 40 test questions, routing got as many right as 'all mid'. Why route at all?",
         ["It's more accurate", "It's cheaper for the same quality: easy questions go to the small model",
          "The mid model is slower", "Routing is required by providers"], "b",
         "Same 38/40, about $40k a month less; the reasoning model added nothing here at 5× the price."),
        ("ExampleBank's fee table changes most months. Where should it live?",
         ["In a fine-tune", "In RAG: re-index the changed document in minutes, and cite it",
          "In the system prompt, edited by hand", "In the model's memory"], "b",
         "A model fine-tuned in August still says 7 days in September. Fine-tune for tone; look facts up."),
    ],
    3: [
        ("Which order lets the prefix cache work?",
         ["Customer's name first, then instructions", "Stable instructions first, then the chat, then the question",
          "Question first", "Random order"], "b",
         "The cache reuses an identical start of the prompt (LLM 11). Anything that changes per request goes last."),
        ("The semantic cache matched 'When does the Bandra branch open?' to an Andheri answer. What fixes it?",
         ["A lower threshold", "Requiring names and numbers to match, and a high threshold",
          "Caching personal questions too", "Turning off embeddings"], "b",
         "Meaning alone isn't enough: places, products and numbers must match exactly."),
        ("300 people ask 'Has my salary been credited yet?' in one second. What does single-flight do?",
         ["Rejects 299 of them", "Makes one model call; the other 299 share its answer",
          "Makes 300 calls in parallel", "Caches the answer forever"], "b",
         "One call instead of 300. (A personal version of that question would go to each customer's own data.)"),
    ],
    4: [
        ("One GPU serves 32 conversations at once instead of 1. What happens?",
         ["Each user gets faster replies", "The GPU makes far more tokens a second; each user gets them a bit slower",
          "Nothing changes", "Memory use drops"], "b",
         "About 80 → 50 tokens a second per user, and 80 → 1,600 for the GPU: the throughput/latency trade-off."),
        ("Why does continuous batching cut the wait for the first token?",
         ["It uses a smaller model", "A new request joins at the next step instead of waiting for the longest reply "
          "in the batch to finish", "It skips the prompt", "It caches answers"], "b",
         "Static batches end together; continuous batches let requests join and leave every step."),
        ("What does PagedAttention save?",
         ["Network time", "KV-cache memory reserved for tokens a conversation never uses (LLM 17)",
          "Training time", "Prompt tokens"], "b",
         "Pages are handed out as conversations grow: about 36 → 121 conversations on the same GPU here."),
    ],
    5: [
        ("What does streaming change?",
         ["The total time to write the reply", "When Asha starts reading: first words at 0.6 s instead of 4 s",
          "The cost", "The answer"], "b",
         "The model writes at the same speed; she just sees the words as they come."),
        ("The provider goes from 80% to 95% busy. What happens to the queue (service 65 ms)?",
         ["It grows a little", "It grows from about 0.26 s to about 1.2 s: queues explode near 100%",
          "It shrinks", "Nothing"], "b",
         "Wait = service × ρ/(1−ρ). Keep utilisation below about 80% to hold the 1 s target."),
        ("Which part of Asha's 0.6 s did prefix caching shorten?",
         ["The network", "Reading the prompt (prefill): only 1,840 fresh tokens", "The gateway", "The queue"], "b",
         "Cached tokens don't need reading again; it also cut their price to 10% (LLM 10)."),
    ],
    6: [
        ("Provider A accepts requests and never answers. Without a timeout, what do customers see?",
         ["An instant error", "A spinning wheel for 30 s, then an error", "Provider B's answer", "A cached answer"],
         "b", "A hung provider is worse than a failing one. Give up after a few seconds and try plan B."),
        ("What does a circuit breaker add on top of timeouts and fallbacks?",
         ["Nothing", "It stops sending requests to the failing provider, so customers don't each wait for the "
          "timeout first", "It fixes Provider A", "It raises the rate limit"], "b",
         "With fallback only, p95 was 3.7 s (everyone waited 3 s on A first); with the breaker, 0.9 s."),
        ("The queue is long. What does load shedding drop first?",
         ["Customer chats", "Low-priority work: suggested replies and summaries", "Everything equally",
          "The most expensive requests"], "b", "Protect what customers feel; defer what can wait."),
    ],
    7: [
        ("Why queue 'open the dispute and send the SMS' instead of doing it before replying?",
         ["It's cheaper", "Asha gets her reply at once; workers do the rest and retry on failure", "Queues are "
          "required by law", "To skip the work"], "b", "Her reply at 4.0 s instead of 9.4 s."),
        ("A worker crashes after opening the dispute and the job is retried. What prevents a second dispute?",
         ["A longer timeout", "An idempotency key (one per customer and transaction)", "A bigger queue",
          "Batch inference"], "b", "The retry finds the dispute already open and does nothing."),
        ("When does running the triage model on your own GPUs beat the API?",
         ["Always", "Above the break-even volume (about 540,000 messages a day here), if you can run it well",
          "Never", "Only at night"], "b",
         "Below it, the API's pay-per-token wins; above it, rent spread over more tokens wins."),
    ],
    8: [
        ("Asha's answer takes 9 s at p95. Which step should you speed up first?",
         ["The fastest step, it's easiest", "A step on the critical path: here, writing the answer (decode)",
          "The search, it's the oldest code", "Every step by 10 %"], "b",
         "Only the critical path sets the total. Decode alone is about 4.4 s of the 6.6 s."),
        ("The input guardrail and the account lookup don't need each other's results. What do you do?",
         ["Run them at the same time (parallel calls)", "Remove the guardrail", "Cache the account",
          "Use a bigger model"], "a", "Parallel calls cut about 0.65 s from the critical path for free."),
        ("Which lever cut the most seconds, and why?",
         ["Prompt optimisation, the prompt is long", "Constrained generation: fewer output tokens, and each one "
          "is written one at a time", "Context compression, it saves the most tokens", "A faster network"], "b",
         "Output tokens cost about 12 ms each; input tokens about 0.07 ms. Compression and trimming mostly save money."),
    ],
}


def _shuffled(quiz: dict) -> dict:
    """The same options in a fixed, mixed order, so the answer isn't always in the same place."""
    out = {}
    for lab, qs in quiz.items():
        out[lab] = []
        for i, (q, opts, ans, why) in enumerate(qs):
            right = opts[ord(ans) - 97]
            order = opts[:]
            random.Random(f"sd-{lab}-{i}").shuffle(order)
            out[lab].append((q, order, "abcd"[order.index(right)], why))
    return out


QUIZ = _shuffled(QUIZ)


def show(lab: int) -> None:
    print(f"Quick check · Lab {lab}: answer with letters, e.g. quiz.check({lab}, \"b a c\")\n")
    for i, (q, opts, _, _) in enumerate(QUIZ[lab], 1):
        print(f"{i}. {q}")
        for letter, o in zip("abcd", opts):
            print(f"   {letter}) {o}")
        print()


def answers(lab: int) -> str:
    return " ".join(a for _, _, a, _ in QUIZ[lab])


def check(lab: int, given: str) -> int:
    """Mark your answers ("b a c"). Prints each with an explanation; returns how many were right."""
    g = given.replace(",", " ").split()
    if not g:
        print(f"Type your answers first, e.g. quiz.check({lab}, \"b a c\")")
        return 0
    right = 0
    for i, (q, opts, ans, why) in enumerate(QUIZ[lab]):
        mine = g[i].lower() if i < len(g) else "-"
        ok = mine == ans
        right += ok
        print(f"{'✅' if ok else '❌'} {i + 1}. "
              f"{'right' if ok else f'you said {mine}; the answer is {ans}) {opts[ord(ans) - 97]}'}\n   {why}")
    print(f"\n{right}/{len(QUIZ[lab])}")
    return right


def markdown(with_answers: bool) -> str:
    out = ["# Quick checks: answers and explanations" if with_answers else "# Quick checks", ""]
    if not with_answers:
        out += ["Three questions per lab. Answers: [quiz_answers.md](quiz_answers.md).", ""]
    for lab, qs in QUIZ.items():
        out += [f"## Lab {lab}", ""]
        for i, (q, opts, ans, why) in enumerate(qs, 1):
            out.append(f"{i}. {q}")
            if with_answers:
                out += [f"   **{ans}) {opts[ord(ans) - 97]}**. {why}", ""]
            else:
                out += [f"   - {letter}) {o}" for letter, o in zip("abcd", opts)] + [""]
    return "\n".join(out)
