"""Lab 5 · Stream back: streaming responses (3), time to first token (4)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "05_stream_back"

CELLS = [
    md(f"""
# Lab 5 · Stream back

{colab_badge(NAME)}

**Time:** about 40 minutes · **Level:** beginner to intermediate · **Runs:** free offline; a Claude key streams a
real reply (a fraction of a cent)

Asha's reply takes about 4 seconds to write. Whether she *feels* 4 seconds or 0.6 depends on when the first words
appear. HelpDesk's target: **first words in under 1 second for 95% of chats**.
"""),
    concept_header(5),
    md("## Setup"),
    code(SETUP),
    code('''from sdlab import bridge, checks, stream'''),
    md(f"""
## Part A · Show the words as they come {concept_tag(3)}
"""),
    code('''display(pd.DataFrame(stream.simulated()))
print(stream.perceived(0.6, 4.0))'''),
    md("""
The model writes at the same speed either way; streaming just shows each piece as it's written. With a Claude key,
here's a real stream, timed:
"""),
    code('''r = stream.real("haiku", bridge.ASHA)
if r["streamed"]:
    print(f"First token after {r['first token (s)']} s; whole reply after {r['whole reply (s)']} s ({r['cost']})")
    display(pd.DataFrame(r["pieces"], columns=["seconds", "piece"]))
else:
    print(r["note"])'''),
    md(f"""
## Part B · Where the first 0.6 s goes {concept_tag(4)}

**Time to first token** is the sum of every step before the first word: network, gateway, policy lookup, the queue at
the provider, and reading the prompt (prefill). Provider B is 80% busy.
"""),
    code('''budget_rows = stream.ttft_budget(0.8)
display(pd.DataFrame(budget_rows))'''),
    md("""
The biggest piece is the **queue**. A queue's wait grows slowly, then explodes as the provider fills up. For one
server, wait = service × ρ / (1 − ρ), where ρ is how busy it is (0 to 1).

**✏️ Exercise 1.** Write `queue_wait(utilisation, service)`. Return `float("inf")` when it's 100% busy or more.
"""),
    code('''def queue_wait(utilisation, service):
    if utilisation >= 1:
        return float("inf")
    return service * utilisation / (1 - utilisation)

queue_wait = checks.check_queue_wait(queue_wait)
for rho in (0.5, 0.8, 0.95):
    print(f"{rho:.0%} busy: queue {queue_wait(rho, stream.SERVICE_S):.2f} s")''',
         '''def queue_wait(utilisation, service):
    raise NotImplementedError   # ✏️ service × ρ / (1 − ρ); infinite at 100%

queue_wait = checks.check_queue_wait(queue_wait)
for rho in (0.5, 0.8, 0.95):
    print(f"{rho:.0%} busy: queue {queue_wait(rho, stream.SERVICE_S):.2f} s")'''),
    code('''display(pd.DataFrame(stream.queue_curve()))'''),
    md("""
Up to 80% busy the target holds; at 90% it's just under 1 s; at 95% it's 1.6 s. Keep providers below about 80% at
the peak: that's why Lab 6 spreads the load over five deployments and two providers.

Prefix caching (Lab 3) already helped here: only 1,840 fresh tokens to read, not 4,840.
"""),
    *playground("⚡ 5 · Stream back", "Move the provider's load and watch the first token."),
    md("""
## Questions to take back
1. Do our chat screens stream? If not, how long do users stare at a spinner?
2. Do we measure time to first token at the 95th percentile, not just the average?
3. How busy are our providers at the peak, and what headroom do we keep?
"""),
    *quick_check(5),
]
