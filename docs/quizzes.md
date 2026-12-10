# Quick checks

Three questions per lab. Answers: [quiz_answers.md](quiz_answers.md).

## Lab 0

1. 35 chat turns arrive a second and each reply takes about 4 s. How many are in progress at once?
   - a) 140 (35 × 4, Little's law)
   - b) It depends on the model only
   - c) 9
   - d) 35

2. The naive design answered no customer chats at 09:00 on salary day. What failed first?
   - a) One deployment's rate limit, and a provider that hung for 30 s with no plan B
   - b) The RAG search
   - c) The CDN
   - d) The prompt was too long

3. Which earlier concept does almost every cost number in this track rest on?
   - a) LLM 19, temperature
   - b) RAG 19, GraphRAG
   - c) LLM 13, token pricing: cost is tokens × price
   - d) RAG 21, nDCG

## Lab 1

1. What should a CDN serve for the chat screen?
   - a) Files that never change (scripts, styles, fonts, logo)
   - b) Everything, including Asha's messages
   - c) Nothing: CDNs are for video
   - d) Only the model's answers

2. Without health checks, why does 'least connections' send almost everything to a dead server?
   - a) The dead server fails requests instantly, so it always looks least busy
   - b) It picks servers at random
   - c) It doesn't: health checks don't matter
   - d) Dead servers have more capacity

3. Business banking starts 3,000 summaries at 09:00. What keeps Asha's chat fast?
   - a) Per-tenant fair queuing and token budgets (SD 3, 7)
   - b) A bigger model
   - c) Longer timeouts
   - d) Turning off the CDN

## Lab 2

1. What does an LLM gateway give you that calling providers directly doesn't?
   - a) Free tokens
   - b) One place for aliases, keys, tenant budgets, logs and failover
   - c) A smaller context window
   - d) Better answers

2. On ExampleBank's 40 test questions, routing got as many right as 'all mid'. Why route at all?
   - a) The mid model is slower
   - b) It's more accurate
   - c) Routing is required by providers
   - d) It's cheaper for the same quality: easy questions go to the small model

3. ExampleBank's fee table changes most months. Where should it live?
   - a) In RAG: re-index the changed document in minutes, and cite it
   - b) In the system prompt, edited by hand
   - c) In the model's memory
   - d) In a fine-tune

## Lab 3

1. Which order lets the prefix cache work?
   - a) Customer's name first, then instructions
   - b) Stable instructions first, then the chat, then the question
   - c) Random order
   - d) Question first

2. The semantic cache matched 'When does the Bandra branch open?' to an Andheri answer. What fixes it?
   - a) Turning off embeddings
   - b) A lower threshold
   - c) Caching personal questions too
   - d) Requiring names and numbers to match, and a high threshold

3. 300 people ask 'Has my salary been credited yet?' in one second. What does single-flight do?
   - a) Makes one model call; the other 299 share its answer
   - b) Makes 300 calls in parallel
   - c) Rejects 299 of them
   - d) Caches the answer forever

## Lab 4

1. One GPU serves 32 conversations at once instead of 1. What happens?
   - a) Memory use drops
   - b) Nothing changes
   - c) The GPU makes far more tokens a second; each user gets them a bit slower
   - d) Each user gets faster replies

2. Why does continuous batching cut the wait for the first token?
   - a) It caches answers
   - b) It uses a smaller model
   - c) It skips the prompt
   - d) A new request joins at the next step instead of waiting for the longest reply in the batch to finish

3. What does PagedAttention save?
   - a) KV-cache memory reserved for tokens a conversation never uses (LLM 16)
   - b) Training time
   - c) Prompt tokens
   - d) Network time

## Lab 5

1. What does streaming change?
   - a) The cost
   - b) The total time to write the reply
   - c) The answer
   - d) When Asha starts reading: first words at 0.6 s instead of 4 s

2. The provider goes from 80% to 95% busy. What happens to the queue (service 65 ms)?
   - a) It shrinks
   - b) It grows from about 0.26 s to about 1.2 s: queues explode near 100%
   - c) Nothing
   - d) It grows a little

3. Which part of Asha's 0.6 s did prefix caching shorten?
   - a) The network
   - b) Reading the prompt (prefill): only 1,840 fresh tokens
   - c) The gateway
   - d) The queue

## Lab 6

1. Provider A accepts requests and never answers. Without a timeout, what do customers see?
   - a) A cached answer
   - b) Provider B's answer
   - c) An instant error
   - d) A spinning wheel for 30 s, then an error

2. What does a circuit breaker add on top of timeouts and fallbacks?
   - a) It raises the rate limit
   - b) It fixes Provider A
   - c) It stops sending requests to the failing provider, so customers don't each wait for the timeout first
   - d) Nothing

3. The queue is long. What does load shedding drop first?
   - a) Everything equally
   - b) Low-priority work: suggested replies and summaries
   - c) Customer chats
   - d) The most expensive requests

## Lab 7

1. Why queue 'open the dispute and send the SMS' instead of doing it before replying?
   - a) To skip the work
   - b) Asha gets her reply at once; workers do the rest and retry on failure
   - c) Queues are required by law
   - d) It's cheaper

2. A worker crashes after opening the dispute and the job is retried. What prevents a second dispute?
   - a) A longer timeout
   - b) An idempotency key (one per customer and transaction)
   - c) Batch inference
   - d) A bigger queue

3. When does running the triage model on your own GPUs beat the API?
   - a) Only at night
   - b) Never
   - c) Above the break-even volume (about 540,000 messages a day here), if you can run it well
   - d) Always

## Lab 8

1. Asha's answer takes 9 s at p95. Which step should you speed up first?
   - a) The fastest step, it's easiest
   - b) Every step by 10 %
   - c) A step on the critical path: here, writing the answer (decode)
   - d) The search, it's the oldest code

2. The input guardrail and the account lookup don't need each other's results. What do you do?
   - a) Use a bigger model
   - b) Remove the guardrail
   - c) Cache the account
   - d) Run them at the same time (parallel calls)

3. Which lever cut the most seconds, and why?
   - a) Constrained generation: fewer output tokens, and each one is written one at a time
   - b) Context compression, it saves the most tokens
   - c) Prompt optimisation, the prompt is long
   - d) A faster network

