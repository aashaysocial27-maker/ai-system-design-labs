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
    code('''from sdlab import bridge, checks, gateway, prices'''),
    md(f"""
## Part A · One front door {concept_tag(16)}

Apps ask for an **alias** such as `helpdesk-chat`, never a provider. The gateway maps the alias to a list of
targets, finds the tenant from the API key, checks the tenant's token budget, calls the first target that works
and logs every call.
"""),
    code('''display(pd.DataFrame([{"alias": a, "targets in order": " → ".join(f"{p} ({m})" for p, m, _ in t)}
                      for a, t in gateway.ALIASES.items()]))
gw = gateway.Gateway()
gw.call("helpdesk-chat", bridge.ASHA, "key-retail-app")
gw.down.add("Provider A")                               # 09:00: Provider A stops answering
gw.call("helpdesk-chat", bridge.ASHA, "key-retail-app")
gw.call("helpdesk-small", "What are your branch timings?", "key-business")
gw.call("helpdesk-chat", bridge.ASHA, "key-stolen")
display(pd.DataFrame(gw.log))'''),
    md("""
One place to change a provider, rotate a key, cap a tenant and see every call. The app never changed. (Without a key
the "offline" reader answers; add a Claude or OpenAI key in the setup cell for real answers through the same
gateway.)

## Part B · The cheapest model that can handle it """ + concept_tag(2) + """

ExampleBank's 40 test questions, answered by the small, mid and reasoning models, and by a **router** that sends
money questions (charges, refunds, fees, disputes) to the mid model, comparisons and plans to the reasoning model,
and the rest to the small one.
"""),
    code('''display(pd.DataFrame(gateway.evaluate_routing()))'''),
    md("""
Routing gets the same 38 of 40 right as "everything to the mid model", for about **$40,000 a month less**. The
reasoning model adds nothing here, at about 8× the mid model's cost per answer.

These 40 questions are mostly about money, so the router sends 24 to the mid model. The decks assume a typical
day's mix of **70% small / 25% mid / 5% reasoning**; you'll price that mix next.
"""),
    code('''display(pd.DataFrame(gateway.routing_table()).head(12))'''),
    md("""
**✏️ Exercise 1.** Write `mix_cost(mix, prices_per_turn)`: the average cost of a turn, given each model's share
and its cost per turn.
"""),
    code('''def mix_cost(mix, prices_per_turn):
    return sum(share * prices_per_turn[size] for size, share in mix.items())

mix_cost = checks.check_mix_cost(mix_cost)
per_turn = {s: prices.turn_cost(s, fresh=1840, cached=3000) for s in ("small", "mid", "reasoning")}
for name, mix in {"all mid": {"mid": 1.0}, "decks' mix": prices.MIX}.items():
    c = mix_cost(mix, per_turn)
    print(f"{name:12} {prices.cents(c):>6} a turn  ${prices.monthly(c):>9,.0f} a month")''',
         '''def mix_cost(mix, prices_per_turn):
    raise NotImplementedError   # ✏️ sum of share × cost per turn

mix_cost = checks.check_mix_cost(mix_cost)
per_turn = {s: prices.turn_cost(s, fresh=1840, cached=3000) for s in ("small", "mid", "reasoning")}
for name, mix in {"all mid": {"mid": 1.0}, "decks' mix": prices.MIX}.items():
    c = mix_cost(mix, per_turn)
    print(f"{name:12} {prices.cents(c):>6} a turn  ${prices.monthly(c):>9,.0f} a month")'''),
    md(f"""
## Part C · Where do the policies live? {concept_tag(12)}

ExampleBank's fee table and reversal times change most months. On 1 September, POL-12 v7 cut duplicate-payment
reversals from 7 working days to 5. A model fine-tuned in August still says 7.
"""),
    code('''display(pd.DataFrame(gateway.rag_vs_finetune()))'''),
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
