# The 33 AI System Design concepts and the earlier concepts they build on

Generated from `sdlab/concepts.py`.

## By step

| # | Concept | Lab | Chain | In one line |
|---|---|---|---|---|
| 1 | CDNs | 1 · Arrive | Traffic | Serve the parts that never change from servers close to the user. |
| 2 | Load balancing | 1 · Arrive | Traffic | Spread requests over many servers so none is overloaded. |
| 3 | Multi-tenant design | 1 · Arrive | Budget | Many customers or apps share one platform, safely and fairly. |
| 4 | LLM gateways (LiteLLM) | 2 · Gateway & route | Traffic | One front door for every model, with the rules in one place. |
| 5 | Model routing | 2 · Gateway & route | Traffic | Send each request to the cheapest model that can handle it well. |
| 6 | RAG vs fine-tuning | 2 · Gateway & route | Traffic | Give the model your knowledge by looking it up, or by training it in. |
| 7 | Token budgets | 3 · Budget & cache | Budget | Set a limit on how many tokens each request and tenant may use. |
| 8 | Context window management | 3 · Budget & cache | Latency | Decide what goes into the model's limited working memory. |
| 9 | Prefix caching | 3 · Budget & cache | Latency | Reuse the work already done on the same start of a prompt. |
| 10 | Semantic caching | 3 · Budget & cache | Budget | Answer repeated questions from memory, even when the words differ. |
| 11 | Single-flight locks | 3 · Budget & cache | Budget | When many identical requests arrive at once, make only one model call. |
| 12 | Throughput vs latency | 4 · Serve the model | Serving | Serve many users per second, or each user fast: you trade one for the other. |
| 13 | Inference serving with vLLM | 4 · Serve the model | Serving | An engine that runs open models on your own GPUs, efficiently. |
| 14 | Continuous batching | 4 · Serve the model | Serving | Let requests join and leave the GPU's batch at every step. |
| 15 | PagedAttention | 4 · Serve the model | Serving | Store each conversation's working memory in small pages, with no waste. |
| 16 | Speculative decoding | 4 · Serve the model | Serving | A small model guesses ahead; the big model checks several words at once. |
| 17 | Streaming responses | 5 · Stream back | Latency | Show the answer word by word as it is written. |
| 18 | Time to first token | 5 · Stream back | Latency | How long until the first words appear: the wait users actually feel. |
| 19 | Provider rate limits | 6 · Survive failure | Resilience | Providers cap how much you can send them per minute. |
| 20 | Timeouts | 6 · Survive failure | Resilience | Decide how long to wait before giving up. |
| 21 | Circuit breakers | 6 · Survive failure | Resilience | Stop calling a service that keeps failing, and test it again later. |
| 22 | Model fallbacks | 6 · Survive failure | Resilience | Have a plan B (and C) when a model is unavailable. |
| 23 | Load shedding | 6 · Survive failure | Resilience | When overloaded, drop the least important work first. |
| 24 | Async job pipelines | 7 · Scale & spend | Cost | Put work that can wait into a queue and do it in the background. |
| 25 | Batch inference | 7 · Scale & spend | Cost | Send many requests together to run later, at a lower price. |
| 26 | GPU vs API cost | 7 · Scale & spend | Cost | Rent a model per token, or run it yourself on GPUs paid by the hour. |
| 27 | Cost optimization | 7 · Scale & spend | Cost | Lower the cost per answer without making answers worse. |
| 28 | Latency waterfall | 8 · Find the slow step | Speed | Time every step of one request on one timeline, to see where the seconds go. |
| 29 | Latency budgets | 8 · Find the slow step | Speed | Split the promised wait into a budget per step, each with an owner. |
| 30 | Parallel calls | 8 · Find the slow step | Speed | Run steps that don't depend on each other at the same time. |
| 31 | Constrained generation | 8 · Find the slow step | Speed | Ask for a short, structured answer: fewer output tokens, a shorter wait. |
| 32 | Context compression | 8 · Find the slow step | Speed | Send fewer input tokens: summarise history, keep only the passage that answers. |
| 33 | Prompt optimisation for speed | 8 · Find the slow step | Speed | Trim the instructions and put the stable part first, so more is cached. |

## Chains

- **Traffic** (1 → 2 → 4 → 5 → 6): How a request finds its way to the right model.
- **Budget** (3 → 7 → 10 → 11): Sharing limited tokens fairly, and never paying twice for the same answer.
- **Latency** (8 → 9 → 18 → 17): What the user feels: how soon the first words appear.
- **Serving** (12 → 13 → 14 → 15 → 16): How one GPU serves many users at once.
- **Resilience** (19 → 20 → 21 → 22 → 23): What happens when a provider is slow, full or down.
- **Cost** (24 → 25 → 26 → 27): Spending less without making users wait.
- **Speed** (28 → 29 → 30 → 31 → 32 → 33): Measure where the time goes, then cut the step that sets the total.

## Bridge from the LLM and RAG tracks

| System Design concept | Builds on | How |
|---|---|---|
| SD 1 · CDNs | new in this track | |
| SD 2 · Load balancing | new in this track | |
| SD 3 · Multi-tenant design | [RAG 15 · Metadata filtering](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | the tenant is one more metadata filter: retail requests only search retail documents |
| SD 4 · LLM gateways (LiteLLM) | [LLM 4 · Free LLM APIs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | the course's own `providers.run` is a small gateway: one call, any provider, the key picked for you |
| SD 5 · Model routing | [LLM 1 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | routing is model selection done per request: the cheapest model that passes, every time |
| SD 5 · Model routing | [LLM 3 · Reasoning models](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | only the hardest few percent need a reasoning model |
| SD 6 · RAG vs fine-tuning | [RAG 1 · Data collection & ingestion](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/01_collect_and_parse.ipynb) (RAG Lab 1) | RAG keeps knowledge current: a changed policy is re-indexed, not re-trained |
| SD 6 · RAG vs fine-tuning | [LLM 24 · LoRA](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | fine-tuning (LoRA) teaches style and habits, not this month's fee table |
| SD 7 · Token budgets | [LLM 11 · Token estimation](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | a budget is checked before the call, so tokens are estimated first |
| SD 7 · Token budgets | [LLM 13 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | every token in the budget has a price |
| SD 8 · Context window management | [LLM 12 · Context window](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | the window is the hard limit; management decides what earns a place in it |
| SD 8 · Context window management | [RAG 4 · Parent-child chunking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | send the section that answers, not the whole document |
| SD 9 · Prefix caching | [LLM 17 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the same prompt caching, now worth thousands of dollars a day at a million requests |
| SD 9 · Prefix caching | [LLM 18 · Cache-friendly order](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the cache only works if the stable part comes first |
| SD 10 · Semantic caching | [RAG 6 · Embeddings](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | a semantic cache looks questions up by meaning, with the same embeddings |
| SD 10 · Semantic caching | [RAG 7 · Cosine similarity](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/03_embed_and_index.ipynb) (RAG Lab 3) | a hit is a cosine similarity above a threshold |
| SD 11 · Single-flight locks | new in this track | |
| SD 12 · Throughput vs latency | [LLM 14 · Transformer](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the model writes one token per step, so every step serves the whole batch |
| SD 13 · Inference serving with vLLM | [LLM 5 · Open vs closed models](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | you can only serve a model yourself if its weights are open |
| SD 13 · Inference serving with vLLM | [LLM 23 · Quantization](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | quantized weights leave more GPU memory for conversations |
| SD 14 · Continuous batching | [LLM 16 · KV cache](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | each conversation in the batch keeps its own KV cache between steps |
| SD 15 · PagedAttention | [LLM 16 · KV cache](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the KV cache is the memory PagedAttention stores in pages |
| SD 16 · Speculative decoding | [LLM 26 · Distillation](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | a small draft model, like a distilled student, guesses for the big one |
| SD 17 · Streaming responses | [LLM 14 · Transformer](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | tokens come out one at a time anyway: streaming just shows them as they come |
| SD 18 · Time to first token | [LLM 17 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | a cached prefix is read faster, so the first token comes sooner |
| SD 18 · Time to first token | [RAG 16 · Reranking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | every search step before the model (rerank, rewrite) adds to the wait |
| SD 19 · Provider rate limits | [LLM 13 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | limits are counted in tokens per minute, the same tokens you pay for |
| SD 20 · Timeouts | new in this track | |
| SD 21 · Circuit breakers | new in this track | |
| SD 22 · Model fallbacks | [LLM 1 · Model selection](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | plan B must also pass your test set: a fallback is a second model choice |
| SD 23 · Load shedding | new in this track | |
| SD 24 · Async job pipelines | [RAG 5 · Contextual retrieval](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | indexing jobs like writing 30,000 contextual prefixes already ran in the background |
| SD 25 · Batch inference | [LLM 13 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | batch prices are about half the normal token price |
| SD 26 · GPU vs API cost | [LLM 5 · Open vs closed models](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/01_choose_the_model.ipynb) (LLM Lab 1) | running it yourself needs an open model |
| SD 26 · GPU vs API cost | [LLM 23 · Quantization](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/07_improve_and_customise.ipynb) (LLM Lab 7) | a quantized model fits on fewer, cheaper GPUs |
| SD 27 · Cost optimization | [LLM 13 · Token pricing](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | cost per answer is tokens times price |
| SD 27 · Cost optimization | [RAG 3 · Chunking strategies](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | smaller, better chunks are fewer tokens on every answer |
| SD 28 · Latency waterfall | [RAG 16 · Reranking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/05_retrieve_and_rank.ipynb) (RAG Lab 5) | every retrieval step (rewrite, search, rerank) is a bar on the waterfall |
| SD 29 · Latency budgets | new in this track | |
| SD 30 · Parallel calls | [RAG 11 · Query rewriting](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/04_rewrite_the_query.ipynb) (RAG Lab 4) | the query rewrite and the account lookup don't need each other, so they can overlap |
| SD 31 · Constrained generation | [LLM 20 · Structured outputs](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/05_model_writes.ipynb) (LLM Lab 5) | structured outputs make the answer short and parseable: fewer tokens to write |
| SD 31 · Constrained generation | [LLM 14 · Transformer](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the model writes one token at a time, so output length sets most of the wait |
| SD 32 · Context compression | [LLM 12 · Context window](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/03_count_and_price.ipynb) (LLM Lab 3) | the context window is what you're filling; fewer tokens are faster to read |
| SD 32 · Context compression | [RAG 4 · Parent-child chunking](https://colab.research.google.com/github/aashaysocial27-maker/rag-concepts-labs/blob/main/notebooks/02_chunk.ipynb) (RAG Lab 2) | parent-child retrieval sends the section that answers, not the whole policy |
| SD 33 · Prompt optimisation for speed | [LLM 17 · Prompt caching](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | a cached prefix is read at a tenth of the price and faster |
| SD 33 · Prompt optimisation for speed | [LLM 18 · Cache-friendly order](https://colab.research.google.com/github/aashaysocial27-maker/llm-concepts-labs/blob/main/notebooks/04_model_reads_it.ipynb) (LLM Lab 4) | the cache only works if the stable part comes first |
