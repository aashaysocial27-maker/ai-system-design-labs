"""Lab 2 · Gateway & route: LLM gateway (16), model routing (2), RAG vs fine-tuning (12)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "02_gateway_and_route"

CELLS = [
    md(f"""
# Lab 2 · Gateway & route

{colab_badge(NAME)}

**Time:** about 50 minutes · **Level:** beginner to intermediate · **Runs:** free offline; with a key the gateway
calls a real model

Three ExampleBank apps call models from four providers. Without a front door, every app holds every provider's key,
writes its own retries and logs nothing in common. The **LLM gateway** is that front door; **routing** decides
which model each question deserves; and **RAG vs fine-tuning** decides where ExampleBank's policies live.
"""),
    concept_header(2),
    md("## Setup"),
    code(SETUP),
    code('''from sdlab import bridge, checks, gateway, prices
# What: Load the course helpers: the bridge, checks, the AI gateway and prices. Why: a gateway is the one place every model call goes through.'''),
    md(f"""
## Part A · One front door {concept_tag(16)}

Apps ask for an **alias** such as `helpdesk-chat`, never a provider. The gateway maps the alias to a list of
targets, finds the tenant from the API key, checks the tenant's token budget, calls the first target that works
and logs every call.
"""),
    code('''display(pd.DataFrame([{"alias": a, "targets in order": " → ".join(f"{p} ({m})" for p, m, _ in t)}
                      for a, t in gateway.ALIASES.items()]))
# What: Show each model alias and the providers it falls back through, in order. Why: apps ask for a role, not a provider, so the gateway can switch providers without code changes.
gw = gateway.Gateway()   # What: Start a gateway. Why: to send calls through it.
gw.call("helpdesk-chat", bridge.ASHA, "key-retail-app")
# What: Send Asha's question as the retail app. Why: a normal call.
gw.down.add("Provider A")                               # 09:00: Provider A stops answering
# What: Mark Provider A as down. Why: providers fail; the 09:00 peak is the worst time.
gw.call("helpdesk-chat", bridge.ASHA, "key-retail-app")
# What: Send the same question again. Why: the gateway should fall back to the next provider.
gw.call("helpdesk-small", "What are your branch timings?", "key-business")
# What: Send a simple question to the small model, as the business app. Why: easy questions don't need an expensive model.
gw.call("helpdesk-chat", bridge.ASHA, "key-stolen")
# What: Send a call with a stolen key. Why: the gateway must refuse it.
display(pd.DataFrame(gw.log))
# What: Show the gateway's log. Why: one log shows every call, provider, cost and refusal.'''),
    md("""
One place to change a provider, rotate a key, cap a tenant and see every call. The app never changed. (Without a key
the "offline" reader answers; add a Claude or OpenAI key in the setup cell for real answers through the same
gateway.)

## Part B · The cheapest model that can handle it """ + concept_tag(2) + """

ExampleBank's 40 test questions, answered by the small, mid and reasoning models, and by a **router** that sends
money questions (charges, refunds, fees, disputes) to the mid model, comparisons and plans to the reasoning model,
and the rest to the small one.
"""),
    code('''display(pd.DataFrame(gateway.evaluate_routing()))
# What: Measure how well questions are routed to the right size of model. Why: sending easy questions to big models wastes money; hard ones to small models loses quality.'''),
    md("""
Routing gets the same 38 of 40 right as "everything to the mid model", for about **$40,000 a month less**. The
reasoning model adds nothing here, at about 8× the mid model's cost per answer.

These 40 questions are mostly about money, so the router sends 24 to the mid model. The decks assume a typical
day's mix of **70% small / 25% mid / 5% reasoning**; you'll price that mix next.
"""),
    code('''display(pd.DataFrame(gateway.routing_table()).head(12))
# What: Show the first 12 routing decisions. Why: see which questions go where, and why.'''),
    md("""
**✏️ Exercise 1.** Write `mix_cost(mix, prices_per_turn)`: the average cost of a turn, given each model's share
and its cost per turn.
"""),
    code('''def mix_cost(mix, prices_per_turn):
    # What: Define the average cost per turn for a mix of model sizes. Why: routing saves money only if the mix is right.
    return sum(share * prices_per_turn[size] for size, share in mix.items())
    # What: Add up each size's share times its cost per turn. Why: a weighted average.

mix_cost = checks.check_mix_cost(mix_cost)   # What: Check your function. Why: the costs below depend on it.
per_turn = {s: prices.turn_cost(s, fresh=1840, cached=3000) for s in ("small", "mid", "reasoning")}
# What: Work out the cost per turn for each size, with part of the prompt cached. Why: realistic prices per answer.
for name, mix in {"all mid": {"mid": 1.0}, "decks' mix": prices.MIX}.items():
    # What: Compare sending everything to the mid model with the slides' mix. Why: see what routing saves.
    c = mix_cost(mix, per_turn)   # What: Work out the cost per turn. Why: the basis for the monthly bill.
    print(f"{name:12} {prices.cents(c):>6} a turn  ${prices.monthly(c):>9,.0f} a month")
    # What: Print it per turn and per month. Why: the saving finance will see.''',
         '''def mix_cost(mix, prices_per_turn):
    # What: Define the average cost per turn for a mix of model sizes. Why: routing saves money only if the mix is right.
    raise NotImplementedError   # ✏️ sum of share × cost per turn
    # What: Your turn: work out the average cost per turn. Why: routing saves money only if the mix is right.

mix_cost = checks.check_mix_cost(mix_cost)   # What: Check your function. Why: the costs below depend on it.
per_turn = {s: prices.turn_cost(s, fresh=1840, cached=3000) for s in ("small", "mid", "reasoning")}
# What: Work out the cost per turn for each size, with part of the prompt cached. Why: realistic prices per answer.
for name, mix in {"all mid": {"mid": 1.0}, "decks' mix": prices.MIX}.items():
    # What: Compare sending everything to the mid model with the slides' mix. Why: see what routing saves.
    c = mix_cost(mix, per_turn)   # What: Work out the cost per turn. Why: the basis for the monthly bill.
    print(f"{name:12} {prices.cents(c):>6} a turn  ${prices.monthly(c):>9,.0f} a month")
    # What: Print it per turn and per month. Why: the saving finance will see.'''),
    md(f"""
## Part C · Where do the policies live? {concept_tag(12)}

ExampleBank's fee table and reversal times change most months. On 1 September, POL-12 v7 cut duplicate-payment
reversals from 7 working days to 5. A model fine-tuned in August still says 7.
"""),
    code('''display(pd.DataFrame(gateway.rag_vs_finetune()))
# What: Compare RAG with fine-tuning on cost, freshness and effort. Why: choose how to teach the model the bank's policies.'''),
    md("""
**Look facts up; fine-tune for tone.** RAG updates in minutes and shows its source; a fine-tune is for how HelpDesk
writes (ExampleBank's voice, Hinglish replies), which rarely changes.
"""),
    *playground("🔀 2 · Gateway & route", "Call through the gateway with Provider A down, and route any question."),
    md("""
## Questions to take back
1. How many places in our code hold a provider key today? Who rotates them?
2. What share of our questions really need our biggest model? Have we tested a smaller one on them?
3. Which of our facts change monthly, and are any of them baked into prompts or fine-tunes?
"""),
    *quick_check(2),
]
