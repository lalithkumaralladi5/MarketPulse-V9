"""Provider-independent FX research utilities; no broker execution."""
import math
import random

def position_units(equity, risk_fraction, entry, stop, quote_to_account=1.0):
    """Units of base currency, before fees, spread and margin constraints."""
    values = (equity, risk_fraction, entry, stop, quote_to_account)
    if not all(math.isfinite(v) and v > 0 for v in values):
        raise ValueError("Inputs must be finite and positive")
    if risk_fraction > 1 or entry == stop:
        raise ValueError("Invalid risk fraction or stop")
    return math.floor(equity * risk_fraction / (abs(entry-stop)*quote_to_account))

def simulate_paths(entry, stop, target, historical_returns, steps=20, trials=10000, seed=42):
    """Bootstrap completed-bar returns; estimates are not calibrated forecasts."""
    returns = tuple(historical_returns)
    if not all(math.isfinite(x) and x > 0 for x in (entry, stop, target)):
        raise ValueError("Prices must be finite and positive")
    if not (stop < entry < target or target < entry < stop):
        raise ValueError("Stop and target must bracket entry")
    if len(returns) < 30 or not all(math.isfinite(x) and x > -1 for x in returns):
        raise ValueError("Need at least 30 valid historical returns")
    if not isinstance(steps,int) or not isinstance(trials,int) or not 1 <= steps <= 1000 or not 1 <= trials <= 10000:
        raise ValueError("Invalid simulation size")
    rng = random.Random(seed)
    counts = dict(target=0, stop=0, unresolved=0)
    long = target > entry
    for _ in range(trials):
        price = entry
        outcome = "unresolved"
        for _ in range(steps):
            price *= 1 + rng.choice(returns)
            if (price >= target if long else price <= target):
                outcome = "target"
                break
            if (price <= stop if long else price >= stop):
                outcome = "stop"
                break
        counts[outcome] += 1
    return {"trials": trials, "counts": counts, "fractions": {k:v/trials for k,v in counts.items()}, "method":"iid historical return bootstrap; bar-close barriers; excludes costs"}
