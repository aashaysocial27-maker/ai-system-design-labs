"""Lab 4 · Serve the model: throughput vs latency (12), vLLM (13), continuous batching (14), PagedAttention (15),
speculative decoding (16)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "04_serve_the_model"

CELLS = [
    md(f"""
# Lab 4 · Serve the model

{colab_badge(NAME)}

**Time:** about 55 minutes · **Level:** intermediate to advanced · **Runs:** free (simulated GPU); real vLLM needs
a GPU runtime

ExampleBank runs its small triage model and its fallback model on its own GPUs (Lab 7 decides whether that's worth
it). This lab is what happens inside one GPU server: how it serves many conversations at once, and the four tricks
that make it fast. The numbers come from a simple model of one GPU writing tokens, not a real one.
"""),
    concept_header(4),
    md("## Setup"),
    code(SETUP),
    code('''from sdlab import checks, serve
# What: Load the course helpers: checks and the model-serving simulator. Why: running your own model means sizing GPUs, which this lets you do on paper.'''),
    md(f"""
## Part A · More at once, each a bit slower {concept_tag(12)}

The model writes one token per step for every conversation in the batch. A step with 32 conversations takes only a
little longer than a step with one, so the GPU makes far more tokens a second, and each user gets theirs a bit
slower.
"""),
    code('''display(pd.DataFrame(serve.batch_curve()))
# What: Show how speed and wait change as more requests share a GPU (batching). Why: bigger batches serve more customers per GPU, but each waits a little longer.'''),
    md("""
From 1 to 32 conversations: the GPU goes from about 80 to 1,600 tokens a second; each user from about 80 to 50.
Choose the batch size by the slowest speed users will accept.

## Part B · Don't wait for the slowest reply """ + concept_tag(14) + """

400 requests at 4 a second. **Static batching** starts a batch and waits for its longest reply before taking anyone
new. **Continuous batching** lets a request join at the next step and leave when it's done.
"""),
    code('''display(pd.DataFrame([serve.batching("static"), serve.batching("continuous")]))
# What: Compare static batching with continuous batching. Why: continuous batching starts new requests as others finish, so GPUs aren't left idle.'''),
    md(f"""
The median wait for the first token drops from about 20 s to about 0.1 s, and the GPU makes more tokens too.

## Part C · Memory for the KV cache {concept_tag(15)}

Every token in a conversation keeps its keys and values in GPU memory (the KV cache). Here that's 128 KB a token.
Reserving room for the longest possible conversation (4,608 tokens) wastes most of it; **PagedAttention** hands out
small pages as each conversation grows.
"""),
    code('''display(pd.DataFrame([serve.kv_memory()]))
# What: Show how much GPU memory the KV cache takes. Why: memory, not speed, usually limits how many chats a GPU can hold.
print("KV cache per token:", serve.kv_bytes_per_token() // 1024, "KB (32 layers × 8 KV heads × 128 × 2 bytes × K and V)")
# What: Print the KV cache size per token and how it's worked out. Why: multiply by context length and chats to size the GPU.'''),
    md(f"""
About 36 → 121 conversations on the same GPU: that's what lets continuous batching keep the batch full.

## Part D · Guess ahead {concept_tag(16)}

A small **draft** model guesses the next `k` tokens; the big model checks all of them in one step and keeps the
guesses up to the first wrong one, plus one token of its own. If each guess is right with probability `alpha`, a
step writes `1 + alpha + alpha² + … + alpha^k` tokens on average.

**✏️ Exercise 1.** Write `tokens_per_step(alpha, k)`.
"""),
    code('''def tokens_per_step(alpha, k):
    # What: Define how many tokens each big-model step produces with speculative decoding. Why: a small draft model guesses ahead, and the big model checks several guesses at once.
    return sum(alpha ** i for i in range(k + 1))
    # What: Add up the chance each guess survives: 1 + alpha + alpha squared + ... up to k. Why: the more often the draft is right, the faster the answer.

tokens_per_step = checks.check_tokens_per_step(tokens_per_step)
# What: Check your function. Why: the result below depends on it.
print("alpha 0.7, k 4:", round(tokens_per_step(0.7, 4), 2), "tokens per big-model step")
# What: Print the result for a draft that's right 70% of the time and guesses 4 ahead. Why: a typical setting.''',
         '''def tokens_per_step(alpha, k):
    # What: Define how many tokens each big-model step produces with speculative decoding. Why: a small draft model guesses ahead, and the big model checks several guesses at once.
    raise NotImplementedError   # ✏️ 1 + alpha + alpha² + ... + alpha^k
    # What: Your turn: add up the expected tokens per step. Why: the more often the draft is right, the faster the answer.

tokens_per_step = checks.check_tokens_per_step(tokens_per_step)
# What: Check your function. Why: the result below depends on it.
print("alpha 0.7, k 4:", round(tokens_per_step(0.7, 4), 2), "tokens per big-model step")
# What: Print the result for a draft that's right 70% of the time and guesses 4 ahead. Why: a typical setting.'''),
    code('''display(pd.DataFrame([serve.speculative(0.7, 4)]))
# What: Show the speed-up for that setting. Why: what customers would notice.
print("Speed-up, by how often the draft is right (rows) and how many it guesses (columns):")
# What: Explain the table below. Why: so it's easy to read.
display(pd.DataFrame(serve.speculative_grid()).set_index("alpha"))
# What: Show the speed-up for each accuracy and number of guesses. Why: guessing further only pays when the draft is usually right.
display(pd.DataFrame(serve.speculative_trace()))
# What: Show a step-by-step example. Why: see guesses accepted and rejected.'''),
    md(f"""
The speed-up includes the draft model's own cost: guessing 8 when the draft is often wrong is slower than guessing 4.
The reply is **exactly** what the big model would have written; only the speed changes.

## Part E · All of it in one server {concept_tag(13)}

**vLLM** is an open-source server that does continuous batching, PagedAttention and speculative decoding for you.
The code below needs a GPU runtime (in Colab: Runtime → Change runtime type → T4 GPU) and isn't run here.
"""),
    code('''print(serve.VLLM_CODE)
# What: Print example code to serve a model with vLLM. Why: the real tool that does batching and KV-cache management for you.'''),
    *playground("⚙️ 4 · Serve the model", "Change the batch size, alpha and k."),
    md("""
## Questions to take back
1. Do we run any models ourselves? With what server, and is it batching continuously?
2. What's the slowest tokens-per-second our users will accept?
3. Do we know how many conversations one GPU holds at once, and what limits it?
"""),
    *quick_check(4),
]
