# The 33 AI System Design concepts and the earlier concepts they build on

Generated from `sdlab/concepts.py`.

## By step

| # | Concept | Lab | Chain | In one line |
|---|---|---|---|---|
| 14 | CDNs | 1 · Arrive | Traffic | Serve the parts that never change from servers close to the user. |
| 1 | Load balancing | 1 · Arrive | Traffic | Spread requests over many servers so none is overloaded. |
| 11 | Multi-tenant design | 1 · Arrive | Budget | Many customers or apps share one platform, safely and fairly. |
| 16 | LLM gateways (LiteLLM) | 2 · Gateway & route | Traffic | One front door for every model, with the rules in one place. |
| 2 | Model routing | 2 · Gateway & route | Traffic | Send each request to the cheapest model that can handle it well. |
| 12 | RAG vs fine-tuning | 2 · Gateway & route | Traffic | Give the model your knowledge by looking it up, or by training it in. |
| 5 | Token budgets | 3 · Budget & cache | Budget | Set a limit on how many tokens each request and tenant may use. |
| 6 | Context window management | 3 · Budget & cache | Latency | Decide what goes into the model's limited working memory. |
| 18 | Prefix caching | 3 · Budget & cache | Latency | Reuse the work already done on the same start of a prompt. |
| 17 | Semantic caching | 3 · Budget & cache | Budget | Answer repeated questions from memory, even when the words differ. |
| 20 | Single-flight locks | 3 · Budget & cache | Budget | When many identical requests arrive at once, make only one model call. |
| 21 | Throughput vs latency | 4 · Serve the model | Serving | Serve many users per second, or each user fast: you trade one for the other. |
| 22 | Inference serving with vLLM | 4 · Serve the model | Serving | An engine that runs open models on your own GPUs, efficiently. |
| 23 | Continuous batching | 4 · Serve the model | Serving | Let requests join and leave the GPU's batch at every step. |
| 24 | PagedAttention | 4 · Serve the model | Serving | Store each conversation's working memory in small pages, with no waste. |
| 25 | Speculative decoding | 4 · Serve the model | Serving | A small model guesses ahead; the big model checks several words at once. |
| 3 | Streaming responses | 5 · Stream back | Latency | Show the answer word by word as it is written. |
| 4 | Time to first token | 5 · Stream back | Latency | How long until the first words appear: the wait users actually feel. |
| 7 | Provider rate limits | 6 · Survive failure | Resilience | Providers cap how much you can send them per minute. |
| 8 | Timeouts | 6 · Survive failure | Resilience | Decide how long to wait before giving up. |
| 9 | Circuit breakers | 6 · Survive failure | Resilience | Stop calling a service that keeps failing, and test it again later. |
| 15 | Model fallbacks | 6 · Survive failure | Resilience | Have a plan B (and C) when a model is unavailable. |
| 19 | Load shedding | 6 · Survive failure | Resilience | When overloaded, drop the least important work first. |
| 10 | Async job pipelines | 7 · Scale & spend | Cost | Put work that can wait into a queue and do it in the background. |
| 27 | Batch inference | 7 · Scale & spend | Cost | Send many requests together to run later, at a lower price. |
| 26 | GPU vs API cost | 7 · Scale & spend | Cost | Rent a model per token, or run it yourself on GPUs paid by the hour. |
| 13 | Cost optimization | 7 · Scale & spend | Cost | Lower the cost per answer without making answers worse. |
| 28 | Latency waterfall | 8 · Find the slow step | Speed | Time every step of one request on one timeline, to see where the seconds go. |
| 29 | Latency budgets | 8 · Find the slow step | Speed | Split the promised wait into a budget per step, each with an owner. |
| 30 | Parallel calls | 8 · Find the slow step | Speed | Run steps that don't depend on each other at the same time. |
| 31 | Constrained generation | 8 · Find the slow step | Speed | Ask for a short, structured answer: fewer output tokens, a shorter wait. |
| 32 | Context compression | 8 · Find the slow step | Speed | Send fewer input tokens: summarise history, keep only the passage that answers. |
| 33 | Prompt optimisation for speed | 8 · Find the slow step | Speed | Trim the instructions and put the stable part first, so more is cached. |

## Chains

- **Traffic** (14 → 1 → 16 → 2 → 12): How a request finds its way to the right model.
- **Budget** (11 → 5 → 17 → 20): Sharing limited tokens fairly, and never paying twice for the same answer.
- **Latency** (6 → 18 → 4 → 3): What the user feels: how soon the first words appear.
- **Serving** (21 → 22 → 23 → 24 → 25): How one GPU serves many users at once.
- **Resilience** (7 → 8 → 9 → 15 → 19): What happens when a provider is slow, full or down.
- **Cost** (10 → 27 → 26 → 13): Spending less without making users wait.
- **Speed** (28 → 29 → 30 → 31 → 32 → 33): Measure where the time goes, then cut the step that sets the total.

## Bridge from the LLM and RAG tracks

| System Design concept | Builds on | How |
|---|---|---|
| SD 1 · Load balancing | new in this track | |
| SD 2 · Model routing | [LLM 16 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | routing is model selection done per request: the cheapest model that passes, every time |
| SD 2 · Model routing | [LLM 19 · Reasoning models](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | only the hardest few percent need a reasoning model |
| SD 3 · Streaming responses | [LLM 2 · Transformer](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | tokens come out one at a time anyway: streaming just shows them as they come |
| SD 4 · Time to first token | [LLM 10 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | a cached prefix is read faster, so the first token comes sooner |
| SD 4 · Time to first token | [RAG 11 · Reranking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | every search step before the model (rerank, rewrite) adds to the wait |
| SD 5 · Token budgets | [LLM 13 · Token estimation](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | a budget is checked before the call, so tokens are estimated first |
| SD 5 · Token budgets | [LLM 12 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | every token in the budget has a price |
| SD 6 · Context window management | [LLM 4 · Context window](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | the window is the hard limit; management decides what earns a place in it |
| SD 6 · Context window management | [RAG 19 · Parent-child chunking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | send the section that answers, not the whole document |
| SD 7 · Provider rate limits | [LLM 12 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | limits are counted in tokens per minute, the same tokens you pay for |
| SD 8 · Timeouts | new in this track | |
| SD 9 · Circuit breakers | new in this track | |
| SD 10 · Async job pipelines | [RAG 18 · Contextual retrieval](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | indexing jobs like writing 30,000 contextual prefixes already ran in the background |
| SD 11 · Multi-tenant design | [RAG 8 · Metadata filtering](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | the tenant is one more metadata filter: retail requests only search retail documents |
| SD 12 · RAG vs fine-tuning | [RAG 1 · Data collection & ingestion](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/01_collect_and_parse.ipynb) (RAG Lab 1) | RAG keeps knowledge current: a changed policy is re-indexed, not re-trained |
| SD 12 · RAG vs fine-tuning | [LLM 23 · LoRA](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | fine-tuning (LoRA) teaches style and habits, not this month's fee table |
| SD 13 · Cost optimization | [LLM 12 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | cost per answer is tokens times price |
| SD 13 · Cost optimization | [RAG 3 · Chunking strategies](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | smaller, better chunks are fewer tokens on every answer |
| SD 14 · CDNs | new in this track | |
| SD 15 · Model fallbacks | [LLM 16 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | plan B must also pass your test set: a fallback is a second model choice |
| SD 16 · LLM gateways (LiteLLM) | [LLM 22 · Free LLM APIs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | the course's own `providers.run` is a small gateway: one call, any provider, the key picked for you |
| SD 17 · Semantic caching | [RAG 4 · Embeddings](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | a semantic cache looks questions up by meaning, with the same embeddings |
| SD 17 · Semantic caching | [RAG 5 · Cosine similarity](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | a hit is a cosine similarity above a threshold |
| SD 18 · Prefix caching | [LLM 10 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the same prompt caching, now worth thousands of dollars a day at a million requests |
| SD 18 · Prefix caching | [LLM 11 · Cache-friendly order](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the cache only works if the stable part comes first |
| SD 19 · Load shedding | new in this track | |
| SD 20 · Single-flight locks | new in this track | |
| SD 21 · Throughput vs latency | [LLM 2 · Transformer](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the model writes one token per step, so every step serves the whole batch |
| SD 22 · Inference serving with vLLM | [LLM 21 · Open vs closed models](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | you can only serve a model yourself if its weights are open |
| SD 22 · Inference serving with vLLM | [LLM 25 · Quantization](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | quantized weights leave more GPU memory for conversations |
| SD 23 · Continuous batching | [LLM 17 · KV cache](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | each conversation in the batch keeps its own KV cache between steps |
| SD 24 · PagedAttention | [LLM 17 · KV cache](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the KV cache is the memory PagedAttention stores in pages |
| SD 25 · Speculative decoding | [LLM 26 · Distillation](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | a small draft model, like a distilled student, guesses for the big one |
| SD 26 · GPU vs API cost | [LLM 21 · Open vs closed models](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | running it yourself needs an open model |
| SD 26 · GPU vs API cost | [LLM 25 · Quantization](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | a quantized model fits on fewer, cheaper GPUs |
| SD 27 · Batch inference | [LLM 12 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | batch prices are about half the normal token price |
| SD 28 · Latency waterfall | [RAG 11 · Reranking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | every retrieval step (rewrite, search, rerank) is a bar on the waterfall |
| SD 29 · Latency budgets | new in this track | |
| SD 30 · Parallel calls | [RAG 16 · Query rewriting](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/04_rewrite_the_query.ipynb) (RAG Lab 4) | the query rewrite and the account lookup don't need each other, so they can overlap |
| SD 31 · Constrained generation | [LLM 9 · Structured outputs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/05_model_writes.ipynb) (LLM Lab 5) | structured outputs make the answer short and parseable: fewer tokens to write |
| SD 31 · Constrained generation | [LLM 2 · Transformer](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the model writes one token at a time, so output length sets most of the wait |
| SD 32 · Context compression | [LLM 4 · Context window](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | the context window is what you're filling; fewer tokens are faster to read |
| SD 32 · Context compression | [RAG 19 · Parent-child chunking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | parent-child retrieval sends the section that answers, not the whole policy |
| SD 33 · Prompt optimisation for speed | [LLM 10 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | a cached prefix is read at a tenth of the price and faster |
| SD 33 · Prompt optimisation for speed | [LLM 11 · Cache-friendly order](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the cache only works if the stable part comes first |
