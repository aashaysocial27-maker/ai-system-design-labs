"""Lab 1 · Arrive: CDN (14), load balancing (1), multi-tenant isolation (11)."""
from nbcommon import SETUP, code, colab_badge, concept_header, concept_tag, md, playground, quick_check

NAME = "01_arrive"

CELLS = [
    md(f"""
# Lab 1 · Arrive

{colab_badge(NAME)}

**Time:** about 45 minutes · **Level:** beginner to intermediate · **Runs:** free, no key needed

Before any model sees Asha's question, three things happen: her phone loads the chat screen, her message reaches
one of six gateway servers, and the platform works out *whose* request it is (Retail banking, Business banking or
ExampleCard all share HelpDesk). Get these wrong and the model's speed doesn't matter.
"""),
    concept_header(1),
    md("## Setup"),
    code(SETUP),
    code('''# Load the course helpers: checks and the edge tools (CDN, load balancer, tenants).
#   Why: the edge is the first thing every customer request meets.
from sdlab import checks, edge'''),
    md(f"""
## Part A · Static files from nearby {concept_tag(14)}

The chat screen is six files that never change between customers (scripts, styles, fonts, a logo). From the data
centre each file is a 200 ms round trip; from a **CDN** edge server in Mumbai, 20 ms. Asha's messages and answers
are personal and still go to the data centre.
"""),
    code('''# Load the chat screen without and with a CDN.
#   Why: a CDN serves files from near the customer, so the app opens faster.
for cdn in (False, True):
    # Simulate the page load.
    #   Why: measure before paying for it.
    p = edge.page_load(use_cdn=cdn)
    # Print how long until the chat screen is ready.
    #   Why: a slow first screen loses customers before they ask anything.
    print(f"CDN {'on ' if cdn else 'off'}: chat screen ready in {p['screen ready (ms)']} ms")
# Show each file the page loads.
#   Why: see which files a CDN speeds up.
display(pd.DataFrame(edge.page_load()["files"]))'''),
    md(f"""
## Part B · Spreading the chats {concept_tag(1)}

Six gateway servers, 35 chats a second, each chat open for about 4 s (sometimes much longer). Server 4 is
unhealthy. Which server should each new chat go to?
"""),
    code('''# Compare ways a load balancer shares chats across servers.
#   Why: the wrong rule overloads one server while others sit idle.
display(pd.DataFrame(edge.compare_balancers()))'''),
    md("""
**Least connections** wins: it sends each chat to the server with the fewest open ones, so a few long chats don't
pile up on one server. Round robin ignores load; random is worse.

**✏️ Exercise 1.** Write `pick_server(open_counts, healthy)`: among *healthy* servers, the one with the fewest
open chats; a tie goes to the lower number.
"""),
    code('''# Define picking a server for the next chat.
#   Why: the load balancer's core decision.
def pick_server(open_counts, healthy):
    # Keep only healthy servers.
    #   Why: never send a customer to a broken server.
    candidates = [i for i in range(len(open_counts)) if healthy[i]]
    # Pick the one with the fewest open chats, lower number on a tie.
    #   Why: chats take very different times, so counting open ones spreads load best.
    return min(candidates, key=lambda i: (open_counts[i], i))

# Check your function.
#   Why: the example below depends on it.
pick_server = checks.check_pick_server(pick_server)
# Print where the next chat goes.
#   Why: server 4 is empty but unhealthy, so it must be skipped.
print("Next chat goes to server", pick_server([12, 30, 18, 22, 0, 9], [True, True, True, True, False, True]))''',
         '''# Define picking a server for the next chat.
#   Why: the load balancer's core decision.
def pick_server(open_counts, healthy):
    # Your turn: pick the healthy server with the fewest open chats.
    #   Why: the load balancer's core decision.
    raise NotImplementedError   # ✏️ only healthy servers; fewest open chats; ties to the lower number

# Check your function.
#   Why: the example below depends on it.
pick_server = checks.check_pick_server(pick_server)
# Print where the next chat goes.
#   Why: server 4 is empty but unhealthy, so it must be skipped.
print("Next chat goes to server", pick_server([12, 30, 18, 22, 0, 9], [True, True, True, True, False, True]))'''),
    md("""
Server 4 has 0 open chats, and is down. Without the `healthy` check, it's the *least busy* server forever: it fails
each request instantly, so it never fills up. Watch:
"""),
    code('''# Balance by fewest open chats, with and without health checks, and show both.
#   Why: without checks, chats keep going to a dead server.
display(pd.DataFrame([edge.balance("least connections", health_checks=h) | {"health checks": h}
                      for h in (True, False)]))'''),
    md(f"""
Without health checks almost every chat fails: a **black hole**. Health checks take the server out of the pool.

## Part C · Whose request is it? {concept_tag(11)}

HelpDesk serves three tenants: Retail (60% of chats), Business banking (30%) and ExampleCard (10%). Each app has its
own API key; the gateway turns the key into a tenant tag.
"""),
    code('''# Try four API keys: two apps, a partner, and a stolen key.
#   Why: every request must be tagged with who sent it.
for key in ("key-retail-app", "key-business", "key-examplecard", "key-stolen"):
    # Print which tenant each key belongs to.
    #   Why: limits, billing and blocking all depend on it.
    print(f"{key:16} ->", edge.tag({"text": "hi"}, key)["tenant"])'''),
    md("""
At 09:00 Business banking starts 3,000 conversation summaries at once. In **one shared line** (first come, first
served), everyone queues behind them. With **a line per tenant and a fair share each** (weighted fair queuing), a
burst slows only the tenant that caused it:
"""),
    code('''# Compare one shared queue with a fair queue per tenant.
#   Why: one busy client shouldn't slow everyone else.
for fair in (False, True):
    # Print which one this is.
    #   Why: keeps the two apart.
    print("fair queue per tenant" if fair else "one shared line")
    # Show each tenant's waits.
    #   Why: fair queues protect the small tenants.
    display(pd.DataFrame(edge.tenants(fair)))'''),
    md("""
Retail goes from over a minute to under 0.1 s; Business still waits for its own summaries, as it should. Lab 3
adds **token budgets** per tenant, so a burst also can't spend another tenant's money.
"""),
    *playground("🚪 1 · Arrive", "Turn the CDN, health checks and fair queuing on and off."),
    md("""
## Questions to take back
1. Which of our screens' files could come from a CDN, and which must not (anything personal)?
2. How do our load balancers know a server is unhealthy, and how fast do they take it out?
3. If one team's batch job floods the platform, does every other team slow down?
"""),
    *quick_check(1),
]
