"""Research-only quote and risk gates. No order execution."""
from math import isfinite, floor
from statistics import mean, stdev

def quote_metrics(bid, ask, bid_qty, ask_qty):
    if not all(isfinite(x) for x in (bid, ask, bid_qty, ask_qty)) or not (0 < bid <= ask and bid_qty > 0 and ask_qty > 0):
        raise ValueError("Invalid quote")
    mid = (bid + ask) / 2
    return {"mid": mid, "spread_bps": 10000 * (ask-bid)/mid,
            "imbalance": (bid_qty-ask_qty)/(bid_qty+ask_qty)}

def pair_zscore(history, current):
    """History contains synchronized log-price spreads, excluding current."""
    if len(history) < 30 or not all(isfinite(x) for x in [*history,current]):
        return None
    sigma = stdev(history)
    return (current-mean(history))/sigma if sigma > 0 else None

def evaluate(*, capital, daily_pnl, entry, stop, lot_size, probability,
             reward, cost, age_seconds, spread_bps, risk_fraction=0.005,
             daily_limit=0.01, max_age=5, max_spread=30):
    """Hypothetical long-premium research only; cost per unit round trip.
    Probability must be independently calibrated, not a heuristic score."""
    values = (capital,daily_pnl,entry,stop,lot_size,probability,reward,cost,
              age_seconds,spread_bps,risk_fraction,daily_limit,max_age,max_spread)
    def wait(reason):
        return {"decision":"WAIT","reason":reason,"quantity":0}
    if not all(isfinite(x) for x in values):
        return wait("nonfinite input")
    if not (capital>0 and entry>stop>=0 and lot_size>=1 and int(lot_size)==lot_size
            and 0<=probability<=1 and reward>0 and cost>=0 and age_seconds>=0
            and spread_bps>=0 and 0<risk_fraction<=0.01 and 0<daily_limit<=0.03
            and max_age>0 and max_spread>0):
        return wait("invalid input")
    if daily_pnl <= -capital*daily_limit:
        return wait("daily loss limit")
    if age_seconds>max_age or spread_bps>max_spread:
        return wait("stale or wide quote")
    loss=entry-stop
    edge=probability*reward-(1-probability)*loss-cost
    if edge<=0:
        return wait("nonpositive expected value")
    budget=min(capital*risk_fraction,capital*daily_limit+min(0,daily_pnl))
    lots=floor(min(budget/(loss+cost),capital/(entry+cost))/lot_size)
    if lots<1:
        return wait("minimum lot exceeds budget")
    return {"decision":"PAPER_CANDIDATE","quantity":int(lots*lot_size),
            "expected_value_per_unit":edge,"planned_risk":lots*lot_size*(loss+cost)}

def breakout_confirmed(previous_high, closes, buffer=0):
    """Two completed closes above prior resistance; not proof of continuation."""
    return (len(closes)>=2 and buffer>=0 and
            all(isfinite(x) for x in [previous_high,buffer,*closes[-2:]]) and
            all(x>previous_high+buffer for x in closes[-2:]))
