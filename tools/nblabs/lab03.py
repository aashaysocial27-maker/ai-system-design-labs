"""Lab 3 · Budget & cache: token budgets (5), context window management (6), prefix caching (18), semantic
caching (17), single-flight (20)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "03_budget_and_cache"

CELLS = [
    md(f"""
# Lab 3 · Budget & cache

{colab_badge(NAME)}

**Time:** about 60 minutes · **Level:** intermediate · **Runs:** free offline; a Claude key shows real prefix caching
(well under a cent)

Every turn sends the model about 4,840 tokens: 3,000 of fixed instructions, 1,200 of chat history, 600 of policy
text and Asha's 40-token question. This lab decides what goes in, what it may cost, and what work can be **reused**
instead of done again.
"""),
    concept_header(3),
    md("## Setup"),
    code(SETUP),
    code('''from sdlab import budget, checks, prices'''),
    md(f"""
## Part A · What fits in the window? {concept_tag(6, 5)}

Asha chatted 25 turns yesterday about a trip abroad. HelpDesk allows **8,000 input tokens** a request (a token
budget). Three ways to include her history:
"""),
    code('''rows = []
for strategy in ("everything", "last 4 turns", "summary"):
    a = budget.assemble(strategy)
    rows.append({"strategy": strategy, **a["parts"], "input tokens": a["input tokens"], "fits 8,000?": a["fits"],
                 "cost (mid model)": prices.cents(a["cost (mid model)"])})
display(pd.DataFrame(rows))'''),
    md("""
"Everything" doesn't fit, and costs most. "Last 4 turns" fits but forgets context; a short **summary** of older turns
keeps what matters for about 40 tokens. ("Everything" also pastes 8 policy sections instead of the 2 that answer
her: more tokens, not better answers.)

Budgets work per **tenant** too: each has a daily token quota, warned at 80% and slowed at 100%.
"""),
    code('''for used in (1.2e9, 2.6e9, 3.1e9):
    print(f"Retail used {used / 1e9:.1f}B of 3B tokens today:", budget.tenant_day(used, 3e9))'''),
    md(f"""
## Part B · Read the same instructions once {concept_tag(18)}

The 3,000 instruction tokens are identical for every customer. **Prefix caching** reuses an identical *start* of the
prompt: cached tokens cost 10% and skip most of the reading. Order matters:
"""),
    code('''display(pd.DataFrame(budget.prefix_order()))'''),
    md("""
**✏️ Exercise 1.** Write `turn_cost(fresh, cached, out, price_in, price_out)`: fresh input tokens at the input
price, cached ones at 10% of it, output at the output price. Prices are in dollars per million tokens.
"""),
    code('''def turn_cost(fresh, cached, out, price_in, price_out):
    return (fresh * price_in + cached * price_in * 0.1 + out * price_out) / 1e6

turn_cost = checks.check_turn_cost(turn_cost)
print("Asha's turn, mid model, 3,000 cached:", prices.cents(turn_cost(1840, 3000, 130, 3.0, 15.0)))
print("Same turn, nothing cached:          ", prices.cents(turn_cost(4840, 0, 130, 3.0, 15.0)))''',
         '''def turn_cost(fresh, cached, out, price_in, price_out):
    raise NotImplementedError   # ✏️ (fresh × in + cached × in × 0.1 + out × out_price) / 1,000,000

turn_cost = checks.check_turn_cost(turn_cost)
print("Asha's turn, mid model, 3,000 cached:", prices.cents(turn_cost(1840, 3000, 130, 3.0, 15.0)))
print("Same turn, nothing cached:          ", prices.cents(turn_cost(4840, 0, 130, 3.0, 15.0)))'''),
    md("With a Claude key, see it for real: the second call reads the long instructions from the cache."),
    code('''from llmlab import keys
if keys.get("anthropic"):
    display(pd.DataFrame(budget.real_prefix_demo("haiku")))
else:
    print("No Claude key: skipped. The table above shows the same effect with the decks' prices.")'''),
    md(f"""
## Part C · Reuse whole answers {concept_tag(17)}

Many questions repeat: *"Andheri branch timings?"*, *"what time does andheri branch open"*. A **semantic cache**
looks questions up by meaning (embeddings, from the RAG track) and returns a stored answer when one is close enough.
Personal questions (*my* salary, *my* refund) are never cached. 15 questions, in order:
"""),
    code('''display(pd.DataFrame(budget.SemanticCache(0.9).evaluate(0.9)["rows"]))'''),
    md("""
*"When does the Bandra branch open?"* got Andheri's answer: same meaning, different branch. Raising the threshold
helps a little; requiring **names and numbers to match** (branches, products, open vs close) fixes it:
"""),
    code('''display(pd.DataFrame(budget.threshold_sweep(guard=False) + budget.threshold_sweep(guard=True)))'''),
    md(f"""
With the guard there are no wrong hits up to 0.9. A wrong answer from a cache is worse than no cache: start strict.
(The personal check is cautious: *"Do I pay to report a double payment?"* is treated as personal and never cached.)

## Part D · 300 people, one question {concept_tag(20)}

At 09:00, 300 people ask *"Has my salary been credited yet?"* within a second. If it's a general answer (*"Salaries
from ExampleCorp are credited at 09:30"*), **single-flight** lets the first request call the model and the other
299 wait for that answer. (A personal version goes to each customer's own account data, never to a shared answer.)
"""),
    code('''display(pd.DataFrame([budget.single_flight(lock=False), budget.single_flight(lock=True)]))'''),
    md("One call instead of 300, and a burst of 5,000 tokens a minute instead of 1.5 million (that burst is what "
       "trips rate limits in Lab 6)."),
    *playground("💰 3 · Budget & cache", "Change the history strategy, the cache threshold and the guard."),
    md("""
## Questions to take back
1. What's our biggest prompt, and what's in it that the model doesn't need?
2. Is the fixed part of our prompt at the start, so it can be cached?
3. Which of our questions are the same for everyone, and which must never be cached?
"""),
    *quick_check(3),
]
