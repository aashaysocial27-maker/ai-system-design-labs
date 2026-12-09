# Facilitator guide

How to run the AI System Design labs with a group: what to set up, three agendas, what to say at each lab, and where
people get stuck. This is the third track, after the [LLM Concepts labs](https://github.com/aashaysocial27-maker/llm-concepts-labs)
and the [RAG Concepts labs](https://github.com/aashaysocial27-maker/rag-concepts-labs). People who did those will
recognise the keys, the playground, the spending cap and Asha.

## Who it's for

| Group | Uses | Needs |
|---|---|---|
| **Engineers, architects, SREs** | the Colab notebooks (Labs 0-7, then the capstone) | a Google account; Python helps |
| **Managers, product owners** | the playground and the 10-15 minute guides in `docs/guides/` | a browser and the link you share |
| **Mixed rooms** | engineers drive the notebooks; managers follow the same step in the playground | both of the above |

Everything runs free with no key. The numbers come from **simulators** (salary-day traffic, a load balancer, a GPU,
queues, a cost model) that use the decks' illustrative numbers: they show the direction and size of each effect,
not production measurements. A Claude key adds a real streamed reply (Lab 5), real prefix caching (Lab 3) and real
answers through the gateway (Lab 2), each well under a cent.

## The back-link rule

Each lab opens with a **"⬅ From earlier tracks"** box: one line per earlier concept the lab *uses*, linked to the
LLM or RAG notebook that teaches it. Nothing is re-taught. If someone hasn't done an earlier track, the link is
where they catch up; if they have, the line is the reminder. Concepts new in this track (CDN, load balancing,
timeouts, circuit breakers, load shedding, single-flight) have no box.

## Before the day (about 1 hour, a week ahead)

1. **Open Lab 0** in Colab and run it. Note anything your network blocks (GitHub, the API hosts).
2. **Decide on keys:** each participant brings one with a limit set; you lend one per table; or none.
3. **The spending cap** is $2 a Python session; change it with `providers.set_budget(...)`.
4. **Start the playground** for the managers: run the "See it in the playground" cell of any lab in Colab and
   share the public link.
5. Share `docs/quizzes.md` (answers in `docs/quiz_answers.md`) and `docs/concepts.md` (the 27 concepts and the
   earlier concepts each builds on).

## Agendas

### Half day (3½ hours): managers and mixed rooms, in the playground

| Time | What | Notes |
|---|---|---|
| 0:00 | **Lab 0**: salary day, twice; Asha's trace | Ask: "what's our busiest minute?" |
| 0:20 | **Lab 1**: CDN, health checks, fair queues | Untick health checks: the black hole |
| 0:45 | **Lab 2**: the gateway with Provider A down; routing | "$40,000 a month for the same 38 answers" |
| 1:10 | **Lab 3**: budgets and caches | The Bandra/Andheri wrong hit is the moment |
| 1:35 | Break | |
| 1:50 | **Labs 4-5**: one GPU, many chats; the first word | Keep Lab 4 short for managers |
| 2:25 | **Lab 6**: the safety-net ladder | Read it row by row, out loud |
| 2:55 | **Lab 7**: what can wait; the cost waterfall | The order of levers, not the last digit |
| 3:15 | Quick checks; the "Questions to take back" | They're the team's production checklist |
| 3:30 | End | |

### Full day: engineers, in the notebooks

| Time | Lab | In the room | Homework |
|---|---|---|---|
| 9:00 | 0 | Setup; Little's law (exercise); salary day | the timeline |
| 9:40 | 1 | Balancers; `pick_server` (exercise); fair queues | CDN files |
| 10:30 | 2 | Gateway log; routing; `mix_cost` (exercise) | RAG vs fine-tune |
| 11:20 | 3 | Context strategies; `turn_cost` (exercise); semantic cache | real prefix caching with a key |
| 12:15 | Lunch | | |
| 13:00 | 4 | Batching; `tokens_per_step` (exercise) | the vLLM code on a GPU runtime |
| 13:50 | 5 | The 0.6 s budget; `queue_wait` (exercise) | a real stream with a key |
| 14:30 | 6 | The ladder; `should_open` (exercise); timeouts | the breaker by hand |
| 15:30 | 7 | Async jobs; `breakeven` (exercise); the waterfall | |
| 16:20 | Quick checks; set the capstone | | Capstone (`09_capstone`) |

### Two days: everything

Day 1: Labs 0-4. Day 2: Labs 5-7, then the capstone, with teams presenting their one-page summary.

## Lab by lab: what to say, where people get stuck

**Lab 0 · From RAG to production.** The naive app answers nothing: it isn't a bad RAG pipeline, it's a good one
with no system around it. Stuck point: "why does everything fail, not just some?" One deployment's rate limit is a
fifth of the peak, and nothing tries anywhere else.

**Lab 1 · Arrive.** The black-hole server surprises people: fast failure looks like spare capacity.

**Lab 2 · Gateway & route.** The 40 test questions are mostly about money, so the router sends most to the mid
model; the decks' 70/25/5 mix is for a typical day. Both are in the notebook.

**Lab 3 · Budget & cache.** The cache threshold is a business decision: a wrong answer costs more than a model call.

**Lab 4 · Serve the model.** Only relevant if you run models yourselves. Speculative decoding doesn't change the
answer, only the speed: people often assume it does.

**Lab 5 · Stream back.** The queue formula is the one idea to keep: waits explode near 100% busy.

**Lab 6 · Survive failure.** Ask the room to predict each row of the ladder before running it. The fallback row
(everyone answered, but 3.7 s) is the one people get wrong.

**Lab 7 · Scale & spend.** The decks end at 0.70¢ a turn; the simulator at 0.37¢. Use the gap to say: measure your
own traffic before trusting anyone's number.

**Capstone.** Teams set every lever, prove the design on salary day, price it and write the one-page summary
(`docs/guides/capstone_for_managers.md` is the manager's reading guide). It's saved as `helpdesk_design.json` for
the end-to-end build.

## When things go wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| "offline" appears with a key set | the key isn't in Colab Secrets under the exact name, or notebook access is off | 🔑 panel → toggle *Notebook access* |
| "no Claude key" in Lab 5 | real streaming needs a Claude key | the simulated stream teaches the same lesson |
| "spending cap reached" | the session spent its cap | `providers.set_budget(5)` in a cell |
| the playground link stopped | the Colab runtime ended | re-run the launch cell; share the new link |
| the vLLM cell does nothing | it's printed, not run: it needs a GPU runtime | Runtime → Change runtime type → T4 GPU |

## Checking learning

Each lab ends with a three-question quick check, and the exercises check themselves with ✅ or a hint. The
capstone's one-page summary is the final assessment.
