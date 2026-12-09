# Quick checks: answers and explanations

## Lab 0

1. 35 chat turns arrive a second and each reply takes about 4 s. How many are in progress at once?
   **a) 140 (35 × 4, Little's law)**. Arrivals per second × seconds each: that's what you size servers, slots and rate limits for.

2. The naive design answered no customer chats at 09:00 on salary day. What failed first?
   **a) One deployment's rate limit, and a provider that hung for 30 s with no plan B**. Demand was about 10 M tokens a minute against a 2 M limit, and Provider A accepted requests and never answered.

3. Which earlier concept does almost every cost number in this track rest on?
   **c) LLM 12, token pricing: cost is tokens × price**. Routing, caching and shorter prompts all work by changing tokens or their price.

## Lab 1

1. What should a CDN serve for the chat screen?
   **a) Files that never change (scripts, styles, fonts, logo)**. Personal, changing data still comes from the data centre; static files come from an edge server nearby.

2. Without health checks, why does 'least connections' send almost everything to a dead server?
   **a) The dead server fails requests instantly, so it always looks least busy**. A 'black hole' server: fast failure looks like spare capacity. Health checks take it out of the pool.

3. Business banking starts 3,000 summaries at 09:00. What keeps Asha's chat fast?
   **a) Per-tenant fair queuing and token budgets (SD 11, 5)**. In one shared line Retail waited over a minute; with a line and a share per tenant, under 0.1 s.

## Lab 2

1. What does an LLM gateway give you that calling providers directly doesn't?
   **b) One place for aliases, keys, tenant budgets, logs and failover**. Apps ask for 'helpdesk-chat'; the gateway decides which provider and key, and records every call.

2. On ExampleBank's 40 test questions, routing got as many right as 'all mid'. Why route at all?
   **d) It's cheaper for the same quality: easy questions go to the small model**. Same 38/40, about $40k a month less; the reasoning model added nothing here at 5× the price.

3. ExampleBank's fee table changes most months. Where should it live?
   **a) In RAG: re-index the changed document in minutes, and cite it**. A model fine-tuned in August still says 7 days in September. Fine-tune for tone; look facts up.

## Lab 3

1. Which order lets the prefix cache work?
   **b) Stable instructions first, then the chat, then the question**. The cache reuses an identical start of the prompt (LLM 11). Anything that changes per request goes last.

2. The semantic cache matched 'When does the Bandra branch open?' to an Andheri answer. What fixes it?
   **d) Requiring names and numbers to match, and a high threshold**. Meaning alone isn't enough: places, products and numbers must match exactly.

3. 300 people ask 'Has my salary been credited yet?' in one second. What does single-flight do?
   **a) Makes one model call; the other 299 share its answer**. One call instead of 300. (A personal version of that question would go to each customer's own data.)

## Lab 4

1. One GPU serves 32 conversations at once instead of 1. What happens?
   **c) The GPU makes far more tokens a second; each user gets them a bit slower**. About 80 → 50 tokens a second per user, and 80 → 1,600 for the GPU: the throughput/latency trade-off.

2. Why does continuous batching cut the wait for the first token?
   **d) A new request joins at the next step instead of waiting for the longest reply in the batch to finish**. Static batches end together; continuous batches let requests join and leave every step.

3. What does PagedAttention save?
   **a) KV-cache memory reserved for tokens a conversation never uses (LLM 17)**. Pages are handed out as conversations grow: about 36 → 121 conversations on the same GPU here.

## Lab 5

1. What does streaming change?
   **d) When Asha starts reading: first words at 0.6 s instead of 4 s**. The model writes at the same speed; she just sees the words as they come.

2. The provider goes from 80% to 95% busy. What happens to the queue (service 65 ms)?
   **b) It grows from about 0.26 s to about 1.2 s: queues explode near 100%**. Wait = service × ρ/(1−ρ). Keep utilisation below about 80% to hold the 1 s target.

3. Which part of Asha's 0.6 s did prefix caching shorten?
   **b) Reading the prompt (prefill): only 1,840 fresh tokens**. Cached tokens don't need reading again; it also cut their price to 10% (LLM 10).

## Lab 6

1. Provider A accepts requests and never answers. Without a timeout, what do customers see?
   **d) A spinning wheel for 30 s, then an error**. A hung provider is worse than a failing one. Give up after a few seconds and try plan B.

2. What does a circuit breaker add on top of timeouts and fallbacks?
   **c) It stops sending requests to the failing provider, so customers don't each wait for the timeout first**. With fallback only, p95 was 3.7 s (everyone waited 3 s on A first); with the breaker, 0.9 s.

3. The queue is long. What does load shedding drop first?
   **b) Low-priority work: suggested replies and summaries**. Protect what customers feel; defer what can wait.

## Lab 7

1. Why queue 'open the dispute and send the SMS' instead of doing it before replying?
   **b) Asha gets her reply at once; workers do the rest and retry on failure**. Her reply at 4.0 s instead of 9.4 s.

2. A worker crashes after opening the dispute and the job is retried. What prevents a second dispute?
   **b) An idempotency key (one per customer and transaction)**. The retry finds the dispute already open and does nothing.

3. When does running the triage model on your own GPUs beat the API?
   **c) Above the break-even volume (about 540,000 messages a day here), if you can run it well**. Below it, the API's pay-per-token wins; above it, rent spread over more tokens wins.

## Lab 8

1. Asha's answer takes 9 s at p95. Which step should you speed up first?
   **c) A step on the critical path: here, writing the answer (decode)**. Only the critical path sets the total. Decode alone is about 4.4 s of the 6.6 s.

2. The input guardrail and the account lookup don't need each other's results. What do you do?
   **d) Run them at the same time (parallel calls)**. Parallel calls cut about 0.65 s from the critical path for free.

3. Which lever cut the most seconds, and why?
   **a) Constrained generation: fewer output tokens, and each one is written one at a time**. Output tokens cost about 12 ms each; input tokens about 0.07 ms. Compression and trimming mostly save money.

