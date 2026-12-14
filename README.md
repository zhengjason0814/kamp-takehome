# KAMP LIVE stream sales report

Sales for one 3-hour TikTok Shop LIVE stream (Nov 14 2026, 7–10 PM ET) in 10-minute blocks,
plus the top 3 products and a tip for the host.

```
pip install -r requirements.txt
python analyze.py   # prints the tables, saves report.png
```

## Results

**Completed revenue: $42,124.45** from 1,800 orders.

![Completed revenue per 10-minute block](report.png)

| Block (PM, ET) | Revenue | Completed | Cancelled | Refunded |
|---|--:|--:|--:|--:|
| 7:00–7:10 | $1,468.50 | 63 | 5 | 3 |
| 7:10–7:20 | $2,308.90 | 110 | 7 | 3 |
| 7:20–7:30 | $2,341.65 | 95 | 4 | 5 |
| 7:30–7:40 | $3,113.05 | 118 | 5 | 6 |
| 7:40–7:50 | $2,687.60 | 105 | 3 | 5 |
| 7:50–8:00 | $2,364.10 | 103 | 5 | 10 |
| 8:00–8:10 | $2,306.35 | 105 | 7 | 2 |
| 8:10–8:20 | $2,681.25 | 107 | 7 | 6 |
| 8:20–8:30 | $2,747.70 | 116 | 5 | 5 |
| **8:30–8:40** | **$3,213.55** | 151 | 13 | 8 |
| 8:40–8:50 | $3,086.10 | 137 | 2 | 5 |
| 8:50–9:00 | $2,010.80 | 87 | 6 | 7 |
| 9:00–9:10 | $2,060.20 | 76 | 11 | 3 |
| 9:10–9:20 | $1,804.45 | 83 | 3 | 4 |
| 9:20–9:30 | $1,486.60 | 77 | 7 | 6 |
| 9:30–9:40 | $1,896.45 | 91 | 6 | 2 |
| 9:40–9:50 | $2,124.00 | 79 | 11 | 4 |
| 9:50–10:00 | $2,423.20 | 97 | 4 | 4 |
| **Total** | **$42,124.45** | **1,800** | **111** | **88** |

There were no empty blocks, but I accounted for that edge case ($0).

### Top 3 products

| # | Product | Revenue | Units sold |
|--:|---|--:|--:|
| 1 | Watercolor Pan Kit (P101) | $12,142.20 | 440 |
| 2 | Glitter Gel Pen Set (24 ct) (P100) | $6,299.40 | 533 |
| 3 | Mini Easel Bundle (P103) | $6,286.60 | 187 |

The Watercolor Pan Kit brought in almost 2x any other product. #2 and #3 are only $12.80 apart.

### Cancellations and refunds

111 cancelled + 88 refunded orders: about **$5,100 (11% of order value) lost**.

## Tip for the host

**The 25%-off Paint Marker deal did well, so they should run another one at the 8:50–9:30 dip.**

- From 8:35 to 8:45 PM, every Paint Marker (P107) order got exactly 25% off. No other product or
  time had a 25% discount, so this looks like a flash deal.
- Paint Markers sold **92 units** in those two blocks vs the usual **11 per block**, around
  **$810 more** revenue even after discounts.
- 8:50–9:30 PM was the **weakest portion of the stream**: $1,841 per block vs $2,569 from 7:10–8:20.

Caveat: this is one stream, so it's a correlation, not proof. The dip could also be viewer fatigue.

## Assumptions

- **Stream window:** 7:00–10:00 PM ET (first order 7:00:01, last 9:59:56), so 18 blocks.
- **Revenue = qty × unit_price − discount.** The discount comes off the order total once, not per item
  (every discount is exactly 10%, 15% or 25% of the total).
- **Revenue counts completed orders only.** Cancelled/refunded are still counted per block.
- **Worst-case cleaning:** rows missing vital info are dropped, as a seller wouldn't want fake revenue.

## Data issues

| order_id | Issue | Handling |
|---|---|---|
| KO-TEST1 | Test order at 6:41 PM, marked completed | Dropped |
| KO-10301 | Duplicate row (same order_id, every field identical) | One copy dropped; real repeat orders have their own order_id and are kept |
| KO-10900 | Status `" Completed "` | Trimmed and lowercased |
| KO-10700 | Unit price `$6.00` | `$` removed |
| KO-11300 | Timestamp `11/14/2026 08:47 PM`, no timezone | Read as ET (fits its neighbors at 8:47 PM) |
| KO-11100 | Missing `qty` | Dropped (worst case, at most $6) |

AI helped with filling in a lot of the info for this README.md! Concised to the best I could have.
