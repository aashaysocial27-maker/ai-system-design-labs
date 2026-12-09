"""Checks for the ✏️ exercises. Each prints ✅ or ❌ with a hint and returns the function to use next: yours if it
passed, else the reference one, so "Run all" always works and later cells still teach."""
from __future__ import annotations



def _ok(msg):
    print("✅", msg)


def _fail(msg, hint):
    print("❌", msg)
    print("   Hint:", hint)
    print("   Using the reference version so the rest of the notebook runs.")


def _safe(fn, *a):
    try:
        return fn(*a), None
    except NotImplementedError:
        return None, "not written yet (it raises NotImplementedError)"
    except Exception as e:  # show learners their error without stopping the notebook
        return None, f"{type(e).__name__}: {e}"


def _run(fn, ref, cases, name, hint, close=None):
    for args in cases:
        got, err = _safe(fn, *args)
        want = ref(*args)
        same = (abs(got - want) <= close if close is not None and isinstance(got, (int, float)) and got is not None
                else got == want)
        if err or not same:
            _fail(f"{name}{args if len(str(args)) < 120 else ''}: " + (err or f"got {got!r}, expected {want!r}"), hint)
            return ref
    _ok(f"{name} works on {len(cases)} cases.")
    return fn


# ------------------------------------------------------------------ Lab 0 · Little's law
def ref_in_flight(per_second: float, seconds: float) -> float:
    return per_second * seconds


def check_in_flight(fn):
    return _run(fn, ref_in_flight, [(35, 4), (11.6, 4), (10.4, 9), (0, 5)], "in_flight",
                "requests in progress = arrivals per second × seconds each (Little's law).", close=1e-6)


# ------------------------------------------------------------------ Lab 1 · least connections
def ref_pick_server(open_counts: list, healthy: list) -> int:
    return min((i for i in range(len(open_counts)) if healthy[i]), key=lambda i: (open_counts[i], i))


def check_pick_server(fn):
    cases = [([12, 30, 18, 22, 0, 9], [True, True, True, True, False, True]),
             ([5, 5, 5], [True, True, True]), ([1, 0, 3], [True, False, True]), ([7, 2, 2, 9], [True] * 4)]
    return _run(fn, ref_pick_server, cases, "pick_server",
                "only healthy servers; the fewest open requests; a tie goes to the lower number.")


# ------------------------------------------------------------------ Lab 2 · routing mix
def ref_mix_cost(mix: dict, prices_per_turn: dict) -> float:
    return sum(share * prices_per_turn[size] for size, share in mix.items())


def check_mix_cost(fn):
    p = {"small": 0.0007, "mid": 0.0084, "reasoning": 0.0696}
    cases = [({"small": 0.7, "mid": 0.25, "reasoning": 0.05}, p), ({"mid": 1.0}, p),
             ({"small": 0.5, "mid": 0.5}, p), ({"reasoning": 1.0}, p)]
    return _run(fn, ref_mix_cost, cases, "mix_cost", "add up share × cost per turn for each model size.",
                close=1e-9)


# ------------------------------------------------------------------ Lab 3 · prefix caching
def ref_turn_cost(fresh: int, cached: int, out: int, price_in: float, price_out: float) -> float:
    return (fresh * price_in + cached * price_in * 0.1 + out * price_out) / 1e6


def check_turn_cost(fn):
    cases = [(1840, 3000, 130, 3.0, 15.0), (4840, 0, 130, 3.0, 15.0), (790, 3000, 130, 0.25, 1.25),
             (0, 0, 0, 3.0, 15.0)]
    return _run(fn, ref_turn_cost, cases, "turn_cost",
                "fresh tokens at the input price, cached at 10% of it, output at the output price; prices are per "
                "million tokens.", close=1e-12)


# ------------------------------------------------------------------ Lab 4 · speculative decoding
def ref_tokens_per_step(alpha: float, k: int) -> float:
    return k + 1 if alpha >= 1 else (1 - alpha ** (k + 1)) / (1 - alpha)


def check_tokens_per_step(fn):
    cases = [(0.7, 4), (0.5, 2), (0.0, 4), (0.9, 8)]
    return _run(fn, ref_tokens_per_step, cases, "tokens_per_step",
                "1 + alpha + alpha² + ... + alpha^k: each guess counts only if every earlier one was right, and the "
                "big model always adds one token.", close=1e-9)


# ------------------------------------------------------------------ Lab 5 · queueing
def ref_queue_wait(utilisation: float, service: float) -> float:
    return float("inf") if utilisation >= 1 else service * utilisation / (1 - utilisation)


def check_queue_wait(fn):
    cases = [(0.8, 0.065), (0.5, 0.1), (0.9, 0.065), (0.0, 1.0)]
    return _run(fn, ref_queue_wait, cases, "queue_wait", "service × ρ / (1 − ρ).", close=1e-9)


# ------------------------------------------------------------------ Lab 6 · circuit breaker
def ref_should_open(recent: list, fails: int = 5) -> bool:
    return list(recent[-10:]).count(False) >= fails


def check_should_open(fn):
    cases = [([True] * 10, 5), ([False] * 5, 5), ([True, False] * 5, 5), ([False] * 4 + [True] * 6, 5),
             ([False] * 6 + [True] * 10, 5), ([False, False, True], 2)]
    return _run(fn, ref_should_open, cases, "should_open",
                "look at the last 10 calls only (False = failed); open when the failures reach `fails`.")


# ------------------------------------------------------------------ Lab 7 · GPU vs API
def ref_breakeven(gpu_month: float, api_cost_per_message: float) -> float:
    return gpu_month / api_cost_per_message / 30


def check_breakeven(fn):
    cases = [(3024, 0.0001875), (3000, 0.001), (1500, 0.0005), (6048, 0.0001875)]
    return _run(fn, ref_breakeven, cases, "breakeven",
                "messages a day at which the API's monthly bill equals the GPUs' monthly rent.", close=1e-6)


# ------------------------------------------------------------------ Lab 8 · Find the slow step
def ref_decode_seconds(tokens: int, tokens_per_second: float) -> float:
    return tokens / tokens_per_second


def check_decode_seconds(fn):
    cases = [(350, 80), (130, 80), (60, 80), (500, 50), (1, 100)]
    return _run(fn, ref_decode_seconds, cases, "decode_seconds",
                "the model writes one token at a time: tokens ÷ tokens a second.", close=1e-6)


def ref_finish_time(takes: dict, needs: dict) -> float:
    end = {}
    for step in takes:   # steps are listed in an order where every step comes after what it needs
        end[step] = max((end[d] for d in needs[step]), default=0.0) + takes[step]
    return max(end.values())


def check_finish_time(fn):
    cases = [({"a": 1.0, "b": 2.0, "c": 0.5}, {"a": [], "b": ["a"], "c": ["b"]}),
             ({"a": 1.0, "b": 2.0, "c": 0.5}, {"a": [], "b": [], "c": ["a", "b"]}),
             ({"a": 0.1, "b": 0.4, "c": 0.3, "d": 1.0}, {"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]}),
             ({"a": 3.0, "b": 0.2}, {"a": [], "b": []})]
    return _run(fn, ref_finish_time, cases, "finish_time",
                "a step starts when everything it needs has ended; the answer is the latest end.", close=1e-6)
