"""The AI System Design Playground: change one design lever, see what happens at 09:00 on salary day.

    from sdlab.playground import launch
    launch()            # in Colab: prints a public link to share; elsewhere http://127.0.0.1:7860

Tabs follow the eight steps of the AI System Design decks, plus Lab 0 and the capstone. Each tab names the SD
concepts it covers and links (one line each) only the earlier LLM and RAG concepts it uses: no re-teaching.
"""
from __future__ import annotations

import os
import sys
import warnings
from dataclasses import replace

import pandas as pd

from llmlab import keys, models, providers

from . import bridge, budget, capstone, concepts, edge, gateway, latency, prices, resilience, serve, spend, stream, traffic

warnings.filterwarnings("ignore", message=".*IProgress not found.*")
CSS = ".gradio-container {max-width: 1250px !important}"


def _df(rows) -> pd.DataFrame:
    return pd.DataFrame(rows) if rows else pd.DataFrame({"": ["(nothing)"]})


def _err(e: Exception) -> str:
    return f"⚠️ {type(e).__name__}: {e}"


def header(lab: int) -> str:
    title, q, ids, _ = concepts.LABS[lab]
    col = concepts.LAB_COLOURS[lab]
    chips = "".join(f"<span style='font:600 11px system-ui;padding:1px 6px;border-radius:8px;background:{col};"
                    f"color:white;margin-right:4px'>SD {i} · {concepts.CONCEPTS[i][0]}</span>" for i in ids)
    return (f"<div style='font:600 15px system-ui'>Step {lab} · {title} <i style='font-weight:400;color:#555'>"
            f"{q}</i></div><div>{chips}</div>")


def back(*ids: int) -> str:
    """The back-link box for a tab: only the earlier concepts these SD concepts use."""
    return concepts.back_box(*ids) or "> Nothing from earlier tracks here: these concepts are new."


def chips(*refs: str) -> str:
    """Inline links to earlier concepts, e.g. chips('LLM 12', 'RAG 3')."""
    out = []
    for r in refs:
        track, cid = r.split()
        out.append(concepts.chip(track, int(cid)))
    return "".join(out)


# ------------------------------------------------------------------ views (plain functions: tested without a browser)
def bridge_view(seed=0):
    s = bridge.salary_day(int(seed))
    return _df(s["summary"]), _df([s["asha"]["naive"] | {"design": "naive"}, s["asha"]["designed"] | {"design":
                                                                                                         "designed"}]), _df(bridge.asha_trace())


def arrive_view(use_cdn, policy, health_checks, fair):
    p = edge.page_load(use_cdn=bool(use_cdn))
    load = f"**Chat screen loads in {p['screen ready (ms)']} ms** ({'CDN on' if use_cdn else 'everything from the data centre'})"
    b = edge.balance(policy, health_checks=bool(health_checks))
    return load, _df(p["files"]), _df([b]), _df(edge.tenants(bool(fair)))


def gateway_view(alias, message, api_key, a_down, session=None):
    try:
        gw = gateway.Gateway(session=session, down={"Provider A"} if a_down else set())
        gw.call(alias, message, api_key)
        return _df(gw.log)
    except Exception as e:
        return _df([{"error": _err(e)}])


def route_view(question):
    size = gateway.route(question)
    msg = f"**{question}** → **{size}** model (`{gateway.SIZE_ALIAS[size]}`)"
    return msg, _df(gateway.evaluate_routing()), _df(gateway.rag_vs_finetune())


def budget_view(strategy, threshold, guard, lock):
    a = budget.assemble(strategy)
    info = (f"**{a['strategy']}**: {a['input tokens']:,} input tokens against a limit of {a['limit']:,}: "
            f"{'fits ✅' if a['fits'] else 'does not fit ❌'} · {a['cost (mid model)']} a turn on the mid model")
    parts = _df([{"part": k, "tokens": v} for k, v in a["parts"].items()])
    sweep = _df(budget.threshold_sweep(guard=bool(guard)))
    cache = budget.SemanticCache(float(threshold), guard=bool(guard)).evaluate(float(threshold))
    rows = cache["rows"]
    return info, parts, _df(budget.prefix_order()), sweep, _df(rows), _df([budget.single_flight(lock=bool(lock))])


def serve_view(max_batch, alpha, k):
    rows = [serve.batching(m, max_batch=int(max_batch)) for m in ("static", "continuous")]
    return (_df(serve.batch_curve()), _df(rows), _df([serve.kv_memory()]),
            _df([serve.speculative(float(alpha), int(k))]), _df(serve.speculative_trace(float(alpha), int(k))))


def stream_view(utilisation, model, message, session=None):
    budget_rows = stream.ttft_budget(float(utilisation))
    total = budget_rows[-1]["seconds"]
    info = f"**First words after {total:.2f} s** at {float(utilisation):.0%} busy (target: under 1 s)"
    try:
        r = stream.real(model, message, session)
    except Exception as e:
        r = {"note": _err(e)}
    real = _df([{k: v for k, v in r.items() if k != "pieces"}])
    return info, _df(budget_rows), _df(stream.queue_curve()), _df(stream.simulated()), real


def survive_view(outcomes, timeout):
    t = resilience.timeouts((30.0, float(timeout))) if float(timeout) != 30.0 else resilience.timeouts((30.0,))
    return (_df(resilience.rate_limits()), _df(resilience.ladder()), _df(t),
            _df(resilience.breaker_demo(outcomes)))


def spend_view(asynchronous, idempotent, per_day):
    j = spend.jobs(bool(asynchronous), bool(idempotent))
    info = (f"**Asha sees her reply at {j['Asha sees her reply at (s)']} s** ({j['mode']}) · disputes opened: "
            f"**{j['disputes opened']}**")
    return (info, _df(j["log"]), _df(spend.batch()), _df([spend.gpu_vs_api(int(per_day))]),
            _df(spend.waterfall()))


LEVERS = ["routing", "prefix_cache", "semantic_cache", "single_flight", "fallback", "breaker", "shedding", "fair",
          "summarise_history"]


def latency_view(parallel, constrained, compressed, optimised, output_tokens):
    r = latency.AS_BUILT
    if parallel:
        r = replace(r, parallel=True)
    if constrained:
        r = replace(r, output_tokens=int(output_tokens))
    if compressed:
        r = replace(r, history_tokens=latency.COMPRESSED.history_tokens, policy_tokens=latency.COMPRESSED.policy_tokens)
    if optimised:
        r = replace(r, instructions_tokens=latency.OPTIMISED.instructions_tokens,
                    cached_tokens=latency.OPTIMISED.cached_tokens)
    r = replace(r, label="yours")
    p = latency.percentiles(r)
    ok = (p["whole p50"] <= latency.TARGET_P50 and p["whole p95"] <= latency.TARGET_P95
          and p["first words p95"] <= latency.TARGET_FIRST)
    info = (f"**Whole answer p50 {p['whole p50']} s · p95 {p['whole p95']} s · first words p95 "
            f"{p['first words p95']} s** · {latency.cost(r) * 100:.3f}¢ an answer · "
            f"{'✅ meets the promise' if ok else '❌ misses the promise'} (p50 ≤ {latency.TARGET_P50} s, "
            f"p95 ≤ {latency.TARGET_P95} s, first words ≤ {latency.TARGET_FIRST} s)")
    cp = latency.critical_path(r)
    return (info, _df(latency.waterfall(r)), "**Critical path:** " + " → ".join(cp["path"]),
            _df(latency.budget_check(r)), _df(latency.levers()))


def design_view(deployments, timeout, picked, recommendation):
    on = set(picked or [])
    d = replace(traffic.DESIGNED, name="yours", deployments=int(deployments), timeout=float(timeout),
                **{lv: lv in on for lv in LEVERS}, in_house=("fallback" in on))
    s = capstone.evaluate(d)
    base = capstone.evaluate(traffic.NAIVE)
    return capstone.summary(s, base, recommendation)


def build_ui():
    import gradio as gr

    model_choices = [(m.label, m.key) for m in models.MODELS.values() if m.provider == "claude"]
    with gr.Blocks(title="AI System Design Playground") as demo:
        gr.HTML('<div style="font:700 24px system-ui;margin:4px 0">🏗️ AI System Design Playground</div>'
                '<div style="font:14px system-ui;color:#4b5563">ExampleBank\'s HelpDesk at a million chat turns a '
                'day. Change one lever and watch 09:00 on salary day, when Provider A stops answering. Concepts are '
                'numbered as in the AI System Design decks; "LLM n" and "RAG n" link back to the earlier tracks.'
                '</div>')
        status = gr.Markdown(f"**Answering now:** {providers.mode()}")
        session = gr.State({})
        with gr.Accordion("🔑 API keys (optional): Claude, OpenAI, Gemini, Grok", open=False):
            gr.Markdown("Keys typed here stay in **this browser tab only**, in memory. Everything else runs free "
                        "offline: the simulators don't need a key. A Claude key streams a real reply (Step 5) and "
                        "sends gateway calls to a real model (Step 2).")
            with gr.Row():
                boxes = {p: gr.Textbox(type="password", label=f"{keys.PROVIDERS[p][2]} key") for p in keys.PROVIDERS}
            use = gr.Button("Use these keys", variant="primary")

            def apply_keys(sess, *vals):
                sess = dict(sess or {})
                for p, v in zip(keys.PROVIDERS, vals):
                    if v and v.strip():
                        sess[p] = v.strip()
                return sess, f"**Answering now:** {providers.mode(sess)}"
            use.click(apply_keys, [session, *boxes.values()], [session, status])
        with gr.Accordion("🗺️ Bridge map: the 27 SD concepts and the earlier concepts they build on", open=False):
            gr.HTML(concepts.map_html())
            gr.Markdown(concepts.bridge_table())

        with gr.Tab("🌉 0 · From RAG to production"):
            gr.Markdown(f"**Lab 0.** {bridge.STORY}")
            gr.Markdown(back(13, 2, 18))
            sb = gr.Button("Run 09:00 on salary day: naive vs designed", variant="primary")
            st = gr.Dataframe(label="Customer chats from 09:00 (Provider A hangs)", wrap=True)
            sa = gr.Dataframe(label="Asha, 09:01", wrap=True)
            sr = gr.Dataframe(label="Asha's turn, stage by stage, with the concepts behind each number", wrap=True)
            sb.click(bridge_view, None, [st, sa, sr])

        with gr.Tab("🚪 1 · Arrive"):
            gr.HTML(header(1))
            gr.Markdown(back(14, 1, 11))
            with gr.Row():
                ac = gr.Checkbox(True, label="CDN for static files (14)")
                ap = gr.Dropdown(edge.POLICIES, value="least connections", label="Load balancing (1)")
                ah = gr.Checkbox(True, label="Health checks")
                af = gr.Checkbox(True, label="Fair queue per tenant (11)")
            ab = gr.Button("Run", variant="primary")
            ai = gr.Markdown()
            with gr.Row():
                af_ = gr.Dataframe(label="Chat screen files")
                abal = gr.Dataframe(label="6 gateways, 35 requests a second, one unhealthy", wrap=True)
            at = gr.Dataframe(label="Business banking starts 3,000 summaries at 09:00: who waits?", wrap=True)
            ab.click(arrive_view, [ac, ap, ah, af], [ai, af_, abal, at])

        with gr.Tab("🔀 2 · Gateway & route"):
            gr.HTML(header(2))
            gr.Markdown(back(16, 2, 12))
            with gr.Row():
                ga = gr.Dropdown(list(gateway.ALIASES), value="helpdesk-chat", label="Model alias")
                gk = gr.Dropdown(["key-retail-app", "key-business", "key-examplecard", "key-stolen"],
                                 value="key-retail-app", label="API key")
                gd = gr.Checkbox(True, label="Provider A is down")
            gm = gr.Textbox(bridge.ASHA, label="Message")
            gb = gr.Button("Call through the gateway", variant="primary")
            gl = gr.Dataframe(label="Gateway log (16)", wrap=True)
            gb.click(gateway_view, [ga, gm, gk, gd, session], gl)
            gr.HTML(f"<div style='font:13px system-ui'>Routing (2) is model choice made per request"
                    f"{chips('LLM 16', 'LLM 19')}; RAG vs fine-tuning (12){chips('RAG 1', 'LLM 23')}</div>")
            rq = gr.Textbox("What are your branch timings?", label="Question to route")
            rb = gr.Button("Route it")
            ri = gr.Markdown()
            rt = gr.Dataframe(label="40 test questions: right answers and cost a month", wrap=True)
            rf = gr.Dataframe(label="Fee table changes 4 times a month: RAG or fine-tune?", wrap=True)
            rb.click(route_view, rq, [ri, rt, rf])

        with gr.Tab("💰 3 · Budget & cache"):
            gr.HTML(header(3))
            gr.Markdown(back(5, 6, 18, 17, 20))
            with gr.Row():
                bs = gr.Radio(["everything", "last 4 turns", "summary"], value="summary",
                              label="Context window (6): Asha's 25 turns from yesterday")
                bt = gr.Slider(0.7, 0.99, 0.95, step=0.01, label="Semantic cache threshold (17)")
                bg = gr.Checkbox(True, label="Names and numbers must match")
                bl = gr.Checkbox(True, label="Single-flight (20)")
            bb = gr.Button("Run", variant="primary")
            bi = gr.Markdown()
            with gr.Row():
                bp = gr.Dataframe(label="Prompt parts (tokens)")
                bo = gr.Dataframe(label="Prefix caching (18): what goes first?", wrap=True)
            with gr.Row():
                bw = gr.Dataframe(label="Threshold sweep", wrap=True)
                bc = gr.Dataframe(label="15 questions through the cache", wrap=True)
            bf = gr.Dataframe(label="300 people ask 'Has my salary been credited?' in one second", wrap=True)
            bb.click(budget_view, [bs, bt, bg, bl], [bi, bp, bo, bw, bc, bf])

        with gr.Tab("⚙️ 4 · Serve the model"):
            gr.HTML(header(4))
            gr.Markdown(back(21, 22, 23, 24, 25))
            with gr.Row():
                vb = gr.Slider(1, 64, 32, step=1, label="Largest batch")
                va = gr.Slider(0.1, 0.95, 0.7, step=0.05, label="Draft model right (alpha)")
                vk = gr.Slider(1, 8, 4, step=1, label="Guesses per step (k)")
            vbtn = gr.Button("Run", variant="primary")
            with gr.Row():
                vc = gr.Dataframe(label="Throughput vs latency (21)")
                vs = gr.Dataframe(label="Static vs continuous batching (22)", wrap=True)
            vm = gr.Dataframe(label="KV-cache memory: reserved vs paged (23, 25)", wrap=True)
            with gr.Row():
                vsp = gr.Dataframe(label="Speculative decoding (24)")
                vtr = gr.Dataframe(label="Step by step", wrap=True)
            vbtn.click(serve_view, [vb, va, vk], [vc, vs, vm, vsp, vtr])

        with gr.Tab("⚡ 5 · Stream back"):
            gr.HTML(header(5))
            gr.Markdown(back(3, 4))
            with gr.Row():
                su = gr.Slider(0.3, 0.98, 0.8, step=0.01, label="How busy Provider B is")
                smod = gr.Dropdown(model_choices, value="haiku", label="Model (real streaming needs a Claude key)")
            smsg = gr.Textbox(bridge.ASHA, label="Message")
            sbtn = gr.Button("Run", variant="primary")
            si = gr.Markdown()
            with gr.Row():
                sbud = gr.Dataframe(label="Where Asha's first 0.6 s goes", wrap=True)
                sq = gr.Dataframe(label="Queue wait as the provider fills up")
            ssim = gr.Dataframe(label="Streamed vs not, second by second", wrap=True)
            sreal = gr.Dataframe(label="A real streamed reply", wrap=True)
            sbtn.click(stream_view, [su, smod, smsg, session], [si, sbud, sq, ssim, sreal])

        with gr.Tab("🛟 6 · Survive failure"):
            gr.HTML(header(6))
            gr.Markdown(back(7, 8, 9, 15, 19))
            with gr.Row():
                fo = gr.Textbox("ok ok fail fail fail fail fail fail fail fail ok ok ok",
                                label="What the provider would say, one call a second", scale=3)
                ft = gr.Slider(0.5, 30, 3, step=0.5, label="Timeout to compare with 30 s (8)", scale=1)
            fb = gr.Button("Run (takes a few seconds)", variant="primary")
            fr = gr.Dataframe(label="Provider rate limits (7)", wrap=True)
            fl = gr.Dataframe(label="Add one safety net at a time", wrap=True)
            with gr.Row():
                fto = gr.Dataframe(label="Timeouts", wrap=True)
                fbr = gr.Dataframe(label="A circuit breaker by hand (9)", wrap=True)
            fb.click(survive_view, [fo, ft], [fr, fl, fto, fbr])

        with gr.Tab("📈 7 · Scale & spend"):
            gr.HTML(header(7))
            gr.Markdown(back(10, 27, 26, 13))
            with gr.Row():
                ja = gr.Checkbox(True, label="Queue the jobs (10)")
                ji = gr.Checkbox(True, label="Idempotency key")
                jd = gr.Number(1_000_000, label="Triage messages a day (26)", precision=0)
            jb = gr.Button("Run", variant="primary")
            jinfo = gr.Markdown()
            jl = gr.Dataframe(label="After the reply", wrap=True)
            jbat = gr.Dataframe(label="200,000 summaries tonight (27)", wrap=True)
            jg = gr.Dataframe(label="Triage model: API or own GPUs", wrap=True)
            gr.HTML(f"<div style='font:13px system-ui'>Each lever builds on an earlier one"
                    f"{chips('LLM 12', 'LLM 16', 'LLM 10', 'LLM 4', 'RAG 4')}</div>")
            jw = gr.Dataframe(label="Cost per turn, one lever at a time (13)", wrap=True)
            jb.click(spend_view, [ja, ji, jd], [jinfo, jl, jbat, jg, jw])

        with gr.Tab("⏱️ 8 · Find the slow step"):
            gr.HTML(header(8))
            gr.Markdown(back(28, 29, 30, 31, 32, 33))
            with gr.Row():
                lp = gr.Checkbox(False, label="Parallel calls (30)")
                lc = gr.Checkbox(False, label="Constrained generation (31)")
                lz = gr.Checkbox(False, label="Context compression (32)")
                lo = gr.Checkbox(False, label="Prompt optimisation (33)")
            lt = gr.Slider(40, 600, 130, step=10, label="Output tokens when constrained")
            lb = gr.Button("Run 2,000 requests", variant="primary")
            linfo = gr.Markdown()
            lw = gr.Dataframe(label="The waterfall (28)", wrap=True)
            lcp = gr.Markdown()
            lbud = gr.Dataframe(label="Each step against its budget (29)", wrap=True)
            llev = gr.Dataframe(label="Every lever, one at a time", wrap=True)
            lb.click(latency_view, [lp, lc, lz, lo, lt], [linfo, lw, lcp, lbud, llev])

        with gr.Tab("🏁 Capstone · Your design"):
            gr.Markdown("Pick your levers. The salary-day simulation and the cost model run on your design, and the "
                        "one-page summary is written for a manager.")
            with gr.Row():
                cd = gr.Slider(1, 8, 5, step=1, label="Deployments")
                ct = gr.Slider(0.5, 30, 3, step=0.5, label="Timeout (s)")
            cl = gr.CheckboxGroup(LEVERS, value=LEVERS, label="Levers")
            cr = gr.Textbox("", label="Your recommendation, in one sentence")
            cb = gr.Button("Evaluate my design", variant="primary")
            co = gr.Markdown()
            cb.click(design_view, [cd, ct, cl, cr], co)
        gr.Markdown("<sub>ExampleBank, Asha, the providers and every number are invented for teaching. The "
                    "simulators use the decks' illustrative numbers: they show the direction and size of each "
                    "effect, not production measurements.</sub>")
    return demo


def launch(share: bool | None = None, port: int | None = None, password: str | None = None, **kw):
    """Start the playground. In Colab, share=True by default and a public link is printed."""
    import gradio as gr
    demo = build_ui()
    if os.environ.get("LLMLAB_NO_LAUNCH") == "1":        # CI: build the app to test it, don't serve it
        print("Playground built (not launched: LLMLAB_NO_LAUNCH=1).")
        return demo
    if share is None:
        share = "google.colab" in sys.modules
    auth = ("learner", password) if password else None
    from llmlab.guide import HEAD
    demo.launch(share=share, server_port=port, auth=auth, prevent_thread_lock=True, css=CSS, head=HEAD,
                theme=gr.themes.Soft(), quiet=True, **kw)
    if not share:
        print(f"Playground running at http://127.0.0.1:{port or os.environ.get('GRADIO_SERVER_PORT', 7860)}")
    return demo
