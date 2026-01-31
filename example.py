"""Quick example: scan Hyperliquid funding rates and print top opportunities."""
from scanner import get_info, scan_funding_rates, filter_opportunities

info = get_info()
markets = scan_funding_rates(info)

print(f"Scanned {len(markets)} markets\n")
print(f"{'Coin':>10}  {'Rate/hr':>10}  {'Ann%':>8}  {'Price':>12}  {'Volume 24h':>14}  {'Signal':>8}")
print(f"{'-'*10}  {'-'*10}  {'-'*8}  {'-'*12}  {'-'*14}  {'-'*8}")

for m in markets[:30]:
    ann = m.funding_rate * 24 * 365 * 100
    signal = "SHORT" if m.funding_rate > 0 else "LONG"
    flag = " <<<" if m.abs_funding >= 0.0001 else ""
    print(f"{m.coin:>10}  {m.funding_rate*100:>+9.4f}%  {ann:>+7.1f}%  ${m.mid_price:>11,.4f}  ${m.volume_24h:>13,.0f}  {signal:>6}{flag}")

opps = filter_opportunities(markets, 0.0001)
print(f"\n{len(opps)} markets above 0.01%/hr threshold")
