# AI System Design Labs

Hands-on labs for the **33 AI System Design concepts** in the AI System Design decks: nine Colab notebooks, one per
step from a customer's message to the bill, a capstone that puts them together, and the **AI System Design
Playground**, an app where you change one design lever (a timeout, a cache threshold, a circuit breaker) and watch
what happens at 09:00 on salary day.

It's the third track:

1. [LLM Concepts labs](https://github.com/aashaysocial27-maker/llm-concepts-labs): what a model does with the text
   it's given.
2. [RAG Concepts labs](https://github.com/aashaysocial27-maker/rag-concepts-labs): how to give it the **right** text.
3. **AI System Design** (this one): how to serve that to **a million chat turns a day**, fast, reliably and at a
   known cost.

Then an end-to-end build puts the three together.

| Lab | Step | Concepts | Notebook | Manager guide |
|---|---|---|---|---|
| 0 | From RAG to production | the bridge: per-answer numbers × a million a day; salary day, twice | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/00_from_rag_to_production.ipynb) | [15 minutes](docs/guides/lab00_for_managers.md) |
| 1 | Arrive | 14 CDNs · 1 Load balancing · 11 Multi-tenant design | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/01_arrive.ipynb) | [guide](docs/guides/lab01_for_managers.md) |
| 2 | Gateway & route | 16 LLM gateways (LiteLLM) · 2 Model routing · 12 RAG vs fine-tuning | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/02_gateway_and_route.ipynb) | [guide](docs/guides/lab02_for_managers.md) |
| 3 | Budget & cache | 5 Token budgets · 6 Context window management · 18 Prefix caching · 17 Semantic caching · 20 Single-flight locks | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/03_budget_and_cache.ipynb) | [guide](docs/guides/lab03_for_managers.md) |
| 4 | Serve the model | 21 Throughput vs latency · 22 Inference serving with vLLM · 23 Continuous batching · 24 PagedAttention · 25 Speculative decoding | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/04_serve_the_model.ipynb) | [guide](docs/guides/lab04_for_managers.md) |
| 5 | Stream back | 3 Streaming responses · 4 Time to first token | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/05_stream_back.ipynb) | [guide](docs/guides/lab05_for_managers.md) |
| 6 | Survive failure | 7 Provider rate limits · 8 Timeouts · 9 Circuit breakers · 15 Model fallbacks · 19 Load shedding | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/06_survive_failure.ipynb) | [guide](docs/guides/lab06_for_managers.md) |
| 7 | Scale & spend | 10 Async job pipelines · 27 Batch inference · 26 GPU vs API cost · 13 Cost optimization | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/07_scale_and_spend.ipynb) | [guide](docs/guides/lab07_for_managers.md) |
| 8 | Find the slow step | 28 Latency waterfall · 29 Latency budgets · 30 Parallel calls · 31 Constrained generation · 32 Context compression · 33 Prompt optimisation for speed | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/08_find_the_slow_step.ipynb) | [guide](docs/guides/lab08_for_managers.md) |
| 9 | **Capstone** | design HelpDesk for a million turns a day; prove it on salary day; the one-page summary | [open in Colab](https://colab.research.google.com/github/aashaysocial27-maker/ai-system-design-labs/blob/main/notebooks/09_capstone.ipynb) | [reading guide](docs/guides/capstone_for_managers.md) |

Running it for a group? See the [facilitator guide](docs/facilitator_guide.md), the [quick checks](docs/quizzes.md)
([answers](docs/quiz_answers.md)) and the [concept list](docs/concepts.md).

Each notebook has ✏️ exercises with automatic checks (a reference answer steps in if yours isn't right yet, so
**Run all** always works); solved versions are in `notebooks/solutions/`. Every lab runs free with no key.

## The story

In the RAG track HelpDesk learned to find ExampleBank's right policy and cite it. Now it serves a million chat turns
a day. At **09:00 on salary day (1 December)**, the busiest minute of the month, 35 chats arrive a second and
**Provider A stops answering**. At 09:01 Asha asks: *"I was charged twice for my electricity bill. Can I get a
refund?"* The designed system answers her via Provider B, first words in **0.6 s**, for **0.84¢**. Each lab
explains one part of that.

## How the tracks link: back-links, not repeats

Students go LLM → RAG → System Design, so each lab names the earlier concepts it **uses**, and only those:

- A **"⬅ From earlier tracks"** box opens every lab: one line per earlier concept, linked to the LLM or RAG notebook
  that teaches it. For example, in Lab 3: *SD 18 uses [LLM 11 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb)*.
  Nothing is taught twice: click to revisit, or skip if you remember.
- Concepts that are new in this track (CDN, load balancing, timeouts, circuit breakers, load shedding,
  single-flight) have no back-links.
- The playground shows the same box on every tab, and small **LLM n / RAG n** chips next to the numbers that rest
  on an earlier concept (the cost waterfall, for one).
- [docs/concepts.md](docs/concepts.md) has the whole map: every SD concept and the earlier concepts it builds on.
- The capstone saves its design to `helpdesk_design.json`, which the end-to-end build reads.

## What runs

| Choice | Cost | Notes |
|---|---|---|
| Simulators | free | Salary-day traffic, load balancing, tenants, a GPU, queues and a cost model, with the decks' illustrative numbers. Every number in the notebooks comes from these. |
| Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 | per token | Key: `ANTHROPIC_API_KEY`. A real streamed reply (Lab 5), real prefix caching (Lab 3), real answers through the gateway (Lab 2). |
| OpenAI, Google Gemini, xAI Grok | per token | Keys: `OPENAI_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`. Answers through the gateway. |

**Keys:** save them in Colab's 🔑 Secrets under the names above, or don't: when you pick a model without a key, the
notebook asks for it (hidden input) and the playground opens its 🔑 panel. Keys typed in the playground stay in your
browser tab, in memory only. **Cost:** real API calls stop once a Python session has spent $2
(`providers.set_budget(5)` to change it).

## The playground

```python
from sdlab.playground import launch
launch()        # in Colab: a public link you can share while the notebook runs
```

- **🌉 0 · From RAG to production**: salary day for the naive and designed systems; Asha's turn, stage by stage.
- **🚪 1 · Arrive**: CDN on/off, four load-balancing policies with and without health checks, fair queues per tenant.
- **🔀 2 · Gateway & route**: call through the gateway with Provider A down; route any question; RAG vs fine-tuning.
- **💰 3 · Budget & cache**: what fits the window, prefix order, the semantic cache threshold and guard, single-flight.
- **⚙️ 4 · Serve the model**: batch size, continuous batching, paged KV memory, speculative decoding.
- **⚡ 5 · Stream back**: the 0.6 s budget, queues near full, and a real stream with a key.
- **🛟 6 · Survive failure**: rate limits, the safety-net ladder, timeouts, a circuit breaker by hand.
- **📈 7 · Scale & spend**: async jobs and idempotency, batch inference, GPU vs API, the cost waterfall.
- **🏁 Capstone · Your design**: pick your levers and get the one-page summary.

## Layout

```
sdlab/             one module per step: edge (CDN, load balancing, tenants), gateway (aliases, routing, RAG vs
                   fine-tune), budget (context, prefix and semantic caching, single-flight), serve (batching, KV
                   memory, speculative decoding), stream (time to first token, queues), resilience (rate limits,
                   timeouts, breakers, fallbacks, shedding), spend (jobs, batch, GPU vs API, cost), traffic (the
                   salary-day simulator), prices, bridge (Lab 0), capstone, concepts (with the back-links), checks
                   for the exercises, quiz, and the playground
llmlab/, raglab/   shared with the earlier tracks: keys, models, providers, the offline demo, the RAG pipeline
notebooks/         learner notebooks (with ✏️ TODOs) and solutions/
tools/             build_notebooks.py (notebooks are built from tools/nblabs/), run_notebooks.py
docs/              guides for managers, facilitator guide, quick checks, the concept list
tests/
```

On a laptop: `pip install -r requirements-dev.txt`, then `pytest -q` and `python tools/run_notebooks.py`.

ExampleBank, Asha, the providers and every number here are fictional or illustrative. Model prices are from
Anthropic's documentation in December 2026 and change: check https://claude.com/pricing.
