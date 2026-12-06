"""Lab 4 · Serve the model: throughput vs latency (21), continuous batching (22), PagedAttention (23),
speculative decoding (24), vLLM (25)."""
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
    code('''from sdlab import checks, serve'''),
    md(f"""
## Part A · More at once, each a bit slower {concept_tag(21)}

The model writes one token per step for every conversation in the batch. A step with 32 conversations takes only a
little longer than a step with one, so the GPU makes far more tokens a second, and each user gets theirs a bit
slower.
"""),
    code('''display(pd.DataFrame(serve.batch_curve()))'''),
    md("""
From 1 to 32 conversations: the GPU goes from about 80 to 1,600 tokens a second; each user from about 80 to 50.
Choose the batch size by the slowest speed users will accept.

## Part B · Don't wait for the slowest reply """ + concept_tag(22) + """

400 requests at 4 a second. **Static batching** starts a batch and waits for its longest reply before taking anyone
new. **Continuous batching** lets a request join at the next step and leave when it's done.
"""),
    code('''display(pd.DataFrame([serve.batching("static"), serve.batching("continuous")]))'''),
    md(f"""
The median wait for the first token drops from about 20 s to about 0.1 s, and the GPU makes more tokens too.

## Part C · Memory for the KV cache {concept_tag(23)}

Every token in a conversation keeps its keys and values in GPU memory (the KV cache). Here that's 128 KB a token.
Reserving room for the longest possible conversation (4,608 tokens) wastes most of it; **PagedAttention** hands out
small pages as each conversation grows.
"""),
    code('''display(pd.DataFrame([serve.kv_memory()]))
print("KV cache per token:", serve.kv_bytes_per_token() // 1024, "KB (32 layers × 8 KV heads × 128 × 2 bytes × K and V)")'''),
    md(f"""
About 36 → 121 conversations on the same GPU: that's what lets continuous batching keep the batch full.

## Part D · Guess ahead {concept_tag(24)}

A small **draft** model guesses the next `k` tokens; the big model checks all of them in one step and keeps the
guesses up to the first wrong one, plus one token of its own. If each guess is right with probability `alpha`, a
step writes `1 + alpha + alpha² + … + alpha^k` tokens on average.

**✏️ Exercise 1.** Write `tokens_per_step(alpha, k)`.
"""),
    code('''def tokens_per_step(alpha, k):
    return sum(alpha ** i for i in range(k + 1))

tokens_per_step = checks.check_tokens_per_step(tokens_per_step)
print("alpha 0.7, k 4:", round(tokens_per_step(0.7, 4), 2), "tokens per big-model step")''',
         '''def tokens_per_step(alpha, k):
    raise NotImplementedError   # ✏️ 1 + alpha + alpha² + ... + alpha^k

tokens_per_step = checks.check_tokens_per_step(tokens_per_step)
print("alpha 0.7, k 4:", round(tokens_per_step(0.7, 4), 2), "tokens per big-model step")'''),
    code('''display(pd.DataFrame([serve.speculative(0.7, 4)]))
print("Speed-up, by how often the draft is right (rows) and how many it guesses (columns):")
display(pd.DataFrame(serve.speculative_grid()).set_index("alpha"))
display(pd.DataFrame(serve.speculative_trace()))'''),
    md(f"""
The speed-up includes the draft model's own cost: guessing 8 when the draft is often wrong is slower than guessing 4.
The reply is **exactly** what the big model would have written; only the speed changes.

## Part E · All of it in one server {concept_tag(25)}

**vLLM** is an open-source server that does continuous batching, PagedAttention and speculative decoding for you.
The code below needs a GPU runtime (in Colab: Runtime → Change runtime type → T4 GPU) and isn't run here.
"""),
    code('''print(serve.VLLM_CODE)'''),
    *playground("⚙️ 4 · Serve the model", "Change the batch size, alpha and k."),
    md("""
## Questions to take back
1. Do we run any models ourselves? With what server, and is it batching continuously?
2. What's the slowest tokens-per-second our users will accept?
3. Do we know how many conversations one GPU holds at once, and what limits it?
"""),
    *quick_check(4),
]
