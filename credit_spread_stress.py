"""Separate rate and credit-spread repricing shocks across fixed cash-flow instruments."""
import argparse
import json
import sys
from pathlib import Path
import math


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = float(value)
    except (ValueError, OverflowError):
        raise ValueError(f"{name} must be numeric") from None
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result

def pv(flows,r,s):
    return math.fsum(a*math.exp(-(r+s)*t) for t,a in flows)


def run(data):
    rate=number(data['continuous_base_rate'],'continuous_base_rate')
    instruments=[]; seen=set()
    for h in data['instruments']:
        ident=h['id']
        if not isinstance(ident,str) or not ident or ident in seen: raise ValueError('instrument IDs must be unique nonempty strings')
        seen.add(ident)
        spread=number(h['continuous_spread'],'continuous_spread')
        quantity=number(h.get('quantity',1),'quantity')
        if quantity<=0: raise ValueError('quantity must be positive')
        flows=[]
        for f in h['cashflows']:
            t=number(f['years'],'years'); a=number(f['amount'],'amount')
            if t<=0 or a<0: raise ValueError('positive times and nonnegative flows required')
            flows.append((t,a*quantity))
        if not flows: raise ValueError('cashflows required for each instrument')
        base=pv(flows,rate,spread)
        if not math.isfinite(base) or base<=0: raise ValueError('positive finite value required')
        instruments.append((ident,spread,flows,base))
    if not instruments: raise ValueError('instruments required')
    scenarios=[]
    base_total=math.fsum(h[3] for h in instruments)
    for sc in data['scenarios']:
        dr=number(sc.get('rate_bp',0),'rate_bp')/10000
        ds=number(sc.get('spread_bp',0),'spread_bp')/10000
        details=[]
        for ident,s,flows,p in instruments:
            only_rate=pv(flows,rate+dr,s)-p
            only_credit=pv(flows,rate,s+ds)-p
            both=pv(flows,rate+dr,s+ds)-p
            interaction=both-only_rate-only_credit
            details.append(dict(id=ident,base_price=p,rate_only_pnl=only_rate,spread_only_pnl=only_credit,interaction_pnl=interaction,combined_pnl=both))
        fields=('rate_only_pnl','spread_only_pnl','interaction_pnl','combined_pnl')
        aggregate={k:math.fsum(d[k] for d in details) for k in fields}
        scenarios.append(dict(rate_bp=dr*10000,spread_bp=ds*10000,instruments=details,portfolio_pnl=aggregate,portfolio_return=aggregate['combined_pnl']/base_total))
    return {'base_value':base_total,'scenarios':scenarios}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
