# One page: speed, cost and business case

Airtel internet support voice agent. 23 December 2026. Anything not measured or sourced is marked **estimate**.

## How fast it replies

| | Measured |
|---|---|
| Median reply | **1.8 seconds** |
| Median, calls made by a person (33 replies, 7 calls) | **3.7 seconds** |
| Median, automated calls (86 replies, 23 calls) | 1.6 seconds |
| Worst reply | **5.0 seconds** |

From 119 agent replies in 30 calls, across every version tested. Measured from the end of the caller's speech to the start of the agent's. The target was a median under 1.5 seconds, so it was missed. About half a second is a deliberate wait, so a pause inside a phone number does not cut the caller off.

## What a call costs

| | |
|---|---|
| Bolna rate, measured from our bills | 5.5 US cents a minute, about ₹5 |
| Full call from greeting to ticket, 136 seconds | 13.75 US cents, about **₹13** |
| Same call handled by a person | **₹125** (estimate: ₹25 a productive minute [1] × 5 minutes) |

₹92.82 to the dollar (open.er-api.com, 23 December 2026).

## Business case

| | |
|---|---|
| Fault calls a month | ~219,000 (estimate: 15.4M home customers [2] × 4.26 faults per 100 [3] ÷ 3 months) |
| Calls finished without a person | 60% (estimate, the pilot will test it) |
| Net saving per call | ₹62 (60% × ₹125 − ₹13) |
| Saving a month if Asha takes every fault call | **₹1.4 crore** (estimate) |
| Setup cost | ₹10 lakh (estimate) |
| Payback if only 10% of calls go to Asha | **Under 1 month** (₹14 lakh saved a month, estimate) |

## Is it ready?

Not yet. 6 of 17 scenarios have a passing call, but only 3 of those 6 with the current call flow. Hindi calls have not passed. Every safety scenario should pass 3 times out of 3 before any customer uses it. See the [test log](../tests/TEST_LOG.md).

## Sources

1. [Edesy, 2026](https://edesy.in/blog/ai-vs-human-call-center-cost-comparison-india-2026.md): ₹25 to ₹30. Edesy sells AI agents, so we use the low end.
2. [Airtel Q2 FY27 highlights, CXOToday](https://cxotoday.com/media-coverage/bharti-airtel-limited-q2-fy27-highlights/)
3. [TelecomLead, citing TRAI](https://telecomlead.com/4g-lte/telecom-complaints-in-india-rise-63-how-airtel-jio-vi-and-bsnl-customers-can-escalate-network-billing-and-broadband-issues-128620). Assumes the figure is quarterly.
