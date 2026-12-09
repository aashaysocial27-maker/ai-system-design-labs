"""The system design simulators, the lessons the notebooks teach, the back-links, the exercise checks and the
playground, all offline."""
import os

os.environ.setdefault("LLMLAB_OFFLINE", "1")
os.environ["LLMLAB_NO_PROMPT"] = "1"
os.environ["LLMLAB_NO_LAUNCH"] = "1"

import json  # noqa: E402

import pytest  # noqa: E402

from sdlab import (bridge, budget, capstone, checks, concepts, edge, gateway, prices, quiz, resilience,  # noqa: E402
                   serve, spend, stream, traffic)


# ------------------------------------------------------------------ the course itself
def test_concepts_and_back_links():
    concepts.check()
    assert sorted(i for lab in concepts.LABS.values() for i in lab[2]) == list(range(1, 34))
    new_in_track = {14, 1, 20, 8, 9, 19, 29}
    for i in range(1, 34):
        assert bool(concepts.BACK.get(i)) == (i not in new_in_track), i
    box = concepts.back_box(2, 12)
    assert "From earlier tracks" in box and "colab.research.google.com" in box
    assert concepts.back_box(14) == ""          # nothing earlier: no box, no re-teaching


def test_back_links_point_only_at_earlier_tracks():
    for rows in concepts.BACK.values():
        for track, cid, why in rows:
            assert track in ("LLM", "RAG")
            e = concepts.earlier(track, cid)
            assert e["url"].endswith(".ipynb") and not why.endswith(".")


def test_quiz():
    for lab in range(0, 9):
        assert len(quiz.QUIZ[lab]) == 3
        assert quiz.check(lab, quiz.answers(lab)) == 3


# ------------------------------------------------------------------ the exercise checks
@pytest.mark.parametrize("name,wrong", [
    ("in_flight", lambda p, s: p + s), ("pick_server", lambda o, h: 0), ("mix_cost", lambda m, p: 0.0),
    ("turn_cost", lambda *a: 0.0), ("tokens_per_step", lambda a, k: 1.0), ("queue_wait", lambda u, s: s),
    ("should_open", lambda r, fails=5: False), ("breakeven", lambda g, c: 0.0)])
def test_checks_accept_the_reference_and_replace_a_wrong_answer(name, wrong):
    check, ref = getattr(checks, f"check_{name}"), getattr(checks, f"ref_{name}")
    assert check(ref) is ref
    assert check(wrong) is ref


# ------------------------------------------------------------------ the lessons
def test_prices_match_the_decks():
    assert prices.prompt_tokens() == 4840
    assert prices.cents(prices.turn_cost("mid")) == "1.65¢"
    assert prices.cents(prices.turn_cost("mid", fresh=1840, cached=3000)) == "0.84¢"


def test_salary_day():
    day = bridge.salary_day()
    naive, designed = day["summary"]
    assert naive["answered"] < 0.05 and designed["answered"] == 1.0
    assert designed["first words p95 (s)"] < 1.0
    a = day["asha"]["designed"]
    assert a["status"] == "ok" and a["provider"] == "Provider B" and a["first words (s)"] < 1.0
    assert bridge.in_flight(35, 4) == 140


def test_arrive():
    assert edge.page_load(use_cdn=True)["screen ready (ms)"] < edge.page_load(use_cdn=False)["screen ready (ms)"]
    rows = {r["policy"]: r for r in edge.compare_balancers()}
    assert rows["least connections"]["p99 wait (s)"] < rows["round robin"]["p99 wait (s)"] < rows["random"]["p99 wait (s)"]
    assert edge.balance(health_checks=False)["failed"] > 0.9 * edge.balance(health_checks=False)["requests"]
    fifo = {r["tenant"]: r for r in edge.tenants(False)}
    fair = {r["tenant"]: r for r in edge.tenants(True)}
    assert fair["retail"]["p95 wait (s)"] < 0.5 < 30 < fifo["retail"]["median wait (s)"]


def test_gateway_and_routing():
    gw = gateway.Gateway(down={"Provider A"})
    row = gw.call("helpdesk-chat", bridge.ASHA)
    assert row["sent to"] == "Provider B" and row["status"] == "ok"
    assert gw.call("helpdesk-chat", "hi", "key-stolen")["status"].startswith("rejected")
    r = {x["design"]: x for x in gateway.evaluate_routing()}
    assert r["routed"]["right"] >= r["all mid"]["right"] and r["routed"]["cost per answer"] < r["all mid"]["cost per answer"]


def test_budget_and_cache():
    assert not budget.assemble("everything")["fits"] and budget.assemble("summary")["fits"]
    order = budget.prefix_order()
    assert order[0]["cost per turn"] == "0.84¢" and order[1]["cost per turn"] == "1.65¢"
    unguarded = {r["threshold"]: r for r in budget.threshold_sweep(guard=False)}
    guarded = {r["threshold"]: r for r in budget.threshold_sweep(guard=True)}
    assert unguarded[0.9]["wrong hits"] > 0 and guarded[0.9]["wrong hits"] == 0 and guarded[0.9]["right hits"] >= 3
    assert budget.single_flight(lock=True)["model calls"] == 1


def test_serve():
    c = serve.batch_curve()
    assert c[0]["tokens/s the GPU makes"] < c[5]["tokens/s the GPU makes"]
    assert c[0]["tokens/s each user sees"] > c[5]["tokens/s each user sees"]
    s, k = serve.batching("static"), serve.batching("continuous")
    assert k["median wait for first token (s)"] < 1 < s["median wait for first token (s)"]
    m = serve.kv_memory()
    assert m["paged: conversations"] > 3 * m["reserved: conversations"]
    assert serve.speculative(0.7, 4)["tokens per big-model step"] == pytest.approx(2.77, abs=0.01)


def test_stream():
    rows = stream.ttft_budget(0.8)
    assert rows[-1]["seconds"] == pytest.approx(sum(r["seconds"] for r in rows[:-1]), abs=0.01)
    assert stream.ttft(0.8) == pytest.approx(0.6, abs=0.02)
    q = {r["provider busy (ρ)"]: r for r in stream.queue_curve()}
    assert q[0.95]["queue (s)"] > 4 * q[0.8]["queue (s)"]
    assert stream.real("haiku")["streamed"] is False          # no key in tests


def test_survive_failure():
    rows = resilience.ladder()
    assert rows[0]["answered"] < 0.8 and rows[3]["answered"] == 1.0
    assert rows[3]["first words p95 (s)"] > 1.0 > rows[4]["first words p95 (s)"]
    assert rows[5]["shed (low priority)"] > 0
    states = [r["breaker after"] for r in resilience.breaker_demo()]
    assert "open" in states and states[-1] == "closed"


def test_scale_and_spend():
    assert spend.jobs(False, False)["disputes opened"] == 2 and spend.jobs(True, True)["disputes opened"] == 1
    assert spend.jobs(True)["Asha sees her reply at (s)"] < spend.jobs(False)["Asha sees her reply at (s)"]
    g = spend.gpu_vs_api()
    assert g["cheaper"] == "own GPUs" and 400_000 < g["break-even (messages a day)"] < 700_000
    w = [float(r["cost per turn"].rstrip("¢")) for r in spend.waterfall()]
    assert w == sorted(w, reverse=True) and w[0] == 1.65


def test_capstone(tmp_path):
    s = capstone.evaluate(capstone.RECOMMENDED)
    base = capstone.evaluate(traffic.NAIVE)
    page = capstone.summary(s, base, "Build it.")
    assert "Build it." in page and "Provider B" in page
    data = json.loads(capstone.save(s, tmp_path / "d.json").read_text())
    assert data["design"]["breaker"] is True and data["cost per turn (USD)"] < base["cost per turn"]


# ------------------------------------------------------------------ the playground
def test_playground_views_and_build():
    from sdlab import playground as P
    assert "From earlier tracks" in P.back(2) and "new" in P.back(14)
    assert len(P.bridge_view()) == 3
    assert P.gateway_view("helpdesk-chat", "hi", "key-retail-app", True).iloc[-1]["sent to"] == "Provider B"
    assert "fits" in P.budget_view("summary", 0.95, True, True)[0]
    assert "First words" in P.stream_view(0.8, "haiku", "hi")[0]
    assert "HelpDesk" in P.design_view(5, 3, P.LEVERS, "")
    P.launch()


def test_latency_story():
    from sdlab import latency, playground
    rows = latency.levers()
    assert rows[0]["meets targets"] is False and rows[-1]["meets targets"] is True
    assert rows[0]["whole p95 (s)"] > 2 * rows[-1]["whole p95 (s)"]
    assert latency.critical_path(latency.AS_BUILT)["total (s)"] > latency.critical_path(latency.PARALLEL)["total (s)"]
    over = [b["step"] for b in latency.budget_check() if not b["ok"]]
    assert "write the answer (decode)" in over
    assert "✅" in playground.latency_view(True, True, True, True, 130)[0]
