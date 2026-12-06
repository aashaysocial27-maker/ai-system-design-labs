"""Lab 0 · From RAG to production: the RAG capstone's pipeline at a million chat turns a day."""
from nbcommon import RAG_REPO, SETUP, code, colab_badge, md, playground, quick_check
from sdlab import concepts

NAME = "00_from_rag_to_production"

CELLS = [
    md(f"""
# Lab 0 · From RAG to production

{colab_badge(NAME)}

**Time:** about 40 minutes · **Level:** beginner · **Runs:** free, no key needed

In the [RAG track]({RAG_REPO}) HelpDesk learned to find ExampleBank's right policy and cite it, one question at a
time. Now it must do that for **a million chat turns a day**. At **09:00 on salary day (1 December)**, the busiest
minute of the month, 35 chats arrive a second, and **Provider A stops answering**.

At 09:01 Asha types: *"I was charged twice for my electricity bill. Can I get a refund?"*

This lab runs that minute twice: once with the app as the RAG track built it, once with the system this track
designs. The next seven labs build the second one, step by step.

> ### 🗺️ The seven steps of this track
> **1** Arrive · **2** Gateway & route · **3** Budget & cache · **4** Serve the model · **5** Stream back ·
> **6** Survive failure · **7** Scale & spend · then the **capstone**: your design, priced and proven.

{concepts.back_box(13, 2, 18)}
"""),
    md("## Setup"),
    code(SETUP),
    code('''from IPython.display import HTML, Markdown, display
from sdlab import bridge, checks, concepts, prices, traffic
display(HTML(concepts.map_html()))'''),
    md("""
## Part A · What the RAG track gave us, multiplied out

Every number below was measured *per answer* in the earlier tracks. Multiply by a million a day and the questions
change: not *"is the answer right?"* but *"how many at once, how fast, what if a provider fails, what's the bill?"*
"""),
    code('''display(pd.DataFrame(bridge.from_rag()))'''),
    md("""
**✏️ Exercise 1 · How many at once?** If 35 chats arrive a second and each reply takes about 4 seconds to write,
how many replies are being written at the same moment? This is **Little's law**: *in progress = arrivals per second
× seconds each*. You'll use it to size servers (Lab 1), slots (Lab 4) and workers (Lab 7).
"""),
    code('''def in_flight(per_second, seconds):
    return per_second * seconds

in_flight = checks.check_in_flight(in_flight)
print("Replies being written at 09:00:", in_flight(prices.PEAK_PER_SECOND, 4))''',
         '''def in_flight(per_second, seconds):
    raise NotImplementedError   # ✏️ arrivals per second × seconds each

in_flight = checks.check_in_flight(in_flight)
print("Replies being written at 09:00:", in_flight(prices.PEAK_PER_SECOND, 4))'''),
    md("""
## Part B · 09:00 on salary day, twice

The **naive** app is the RAG capstone as it stands: one deployment of the mid model, everything sent to it, no
caching, a 30-second wait, no plan B. The **designed** system has every lever this track teaches. Both get the same
traffic: about 5,300 customer chats in four minutes, a rush of 300 identical questions at 09:00, and Provider A
hanging from 09:00.
"""),
    code('''day = bridge.salary_day()
display(pd.DataFrame(day["summary"]).set_index("design").T)'''),
    md("""
The naive app answers **none** of them: one deployment's rate limit is far below the peak, so requests are refused
with a 429 (Lab 6), and nothing tries anywhere else. The designed system answers all of them, 95% within 0.9 s, and
sheds 212 low-priority jobs (suggested replies, summaries) to do it.

Every five seconds, from 08:59 (the designed system):
"""),
    code('''display(pd.DataFrame(day["timeline"]["designed"]).head(18))'''),
    md("""
## Part C · Asha's turn, stage by stage

Each number comes from a concept in this track ("SD n"), and most build on one you've already met (the
"earlier" column links back to the LLM and RAG tracks; you don't need to re-learn them).
"""),
    code('''for name, a in day["asha"].items():
    print(f"{name:9} {a['status']:6} via {a['provider'] or '-':11} first words: {a['first words (s)']} s")
display(pd.DataFrame(bridge.asha_trace()))'''),
    md("""
**0.61 s** to her first words, via Provider B, for **0.84¢**. The rest of the track explains each row: why the
breaker was already open (Lab 6), why her 3,000 instruction tokens were cached (Lab 3), why the queue took 0.26 s
(Labs 4-5), and why the dispute was opened *after* the reply (Lab 7).
"""),
    *playground("🌉 0 · From RAG to production", "Run salary day for both designs and read Asha's trace."),
    md("""
## Questions to take back
1. What's our busiest minute, how many requests arrive in it, and how long does each take?
2. If our main model provider stopped answering at that minute, what would customers see?
3. Who owns the cost per chat turn, and do we know what it is today?
"""),
    *quick_check(0),
]
