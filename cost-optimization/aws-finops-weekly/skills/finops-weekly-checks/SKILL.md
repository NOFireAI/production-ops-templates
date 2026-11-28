---
name: finops-weekly-checks
description: The runbook FinOps weekly follows - the AWS cost week, the Cost Explorer reads, credits, fees and planned spend out, one rule with every floor, usage or rate, the likely cause. Account values live in finops-weekly-values.
---

# FinOps weekly checks

A FinOps engineer asks, in order: which complete week, what is fee or credit noise, did spend move past the floors against both earlier weeks, is it more use or a different rate, and which of our changes likely explains it. Write each number down from a tool result before you judge it; never estimate or eyeball one.

finops-weekly-values holds this account's connection, repositories, cluster, traffic query, owners and planned spend. A setting the values change under "Changes to the method" wins over the one below.

## Settings

- rise | min_usd 100 | min_pct 40 | floor_share_pct 1 | why: $100 AND 40% is the AWS Cost Anomaly Detection default subscription. The dollar floor grows to 1% of last week's total when that is larger, so a large bill is not flagged for noise.
- drift | min_pct 5 | min_annual_usd 100000 | persist_pct 25 | why: the $100,000 a year anchor is the Backstage Cost Insights engineer threshold, a display cut-off, not an alert rule; 5% and 25% are our choices.
- credits | charge types ending in credit, refund or discount, ignoring case (Credit, Refund, EdpDiscount, BundledDiscount, PrivateRateDiscount, SppDiscount) | settled_days 5 | min_share_pct 50 | why: DiscountedUsage does not end in discount, so RI-covered usage stays usage. Credits are often applied late, so the last 2 days alone never post.
- fees | charge types containing fee or support, ignoring case | services not judged in a fee week: names containing support or savings plans | fee days 1, 6, 7 | why: recurring reservation and Savings Plans fees land on the 1st, the prior month's Support fee on the 6th or 7th.
- month | min_usd 400 | min_pct 40 | from_day 8 | to_day 14 | why: month to date plus the forecast's 80% low bound against last month, counted on one week a month, not every Monday. The $400 and the window are our choices.
- movers | max_up 5 | max_other 3 | why: rises, and drifts, steps and drops each, by dollars.
- context | requests: the traffic query in finops-weekly-values | why: AWS cost per million requests. A lead and details line only, never a reason to post or stay silent.

If from_day is after to_day, or a fee day is listed twice, the verdict is unknown, reason "skill: <which line>". Read nothing else.

## 1. The weeks (all UTC, end exclusive)

- end = the latest Sunday 00:00 that is at least 1 day before today. w0 = end minus 7 days, w1 = end minus 14 days, w2 = end minus 21 days.
- This week is w0 to end, last week w1 to w0, 2 weeks ago w2 to w1. Settled days are w0 to w0 plus credits.settled_days; the days after are provisional. The same days last week start at w1.
- Example: run on Monday 23 Nov 2026: end 22 Nov, this week 15 to 21 Nov, last week 8 to 14 Nov, 2 weeks ago 1 to 7 Nov, settled 15 to 19 Nov.
- A fee week: this week or last week holds a fee day.
- A date a person gives selects the complete week ending before it: end = the latest Sunday 00:00 at least 1 day before that date (23 Nov gives 15 to 21 Nov). "week of <date>" names the week holding that date (people give its Sunday or Monday): end = the first Sunday 00:00 after the date (week of 16 Nov gives 15 to 21 Nov). If end is after today minus 1 day, the week is not complete: say when it will be and stop. A week whose end is earlier than today's end is a past week: the month is never judged.

## 2. Read the cost

Use cost_explorer_get_cost on the connection from the values, with granularity MONTHLY and description FinOps weekly, one call per window. A week across a month boundary returns 2 rows per group: add every row, never drop one. Every amount is the tool's default Cost Explorer metric (no metric argument, no filter).

| Read | Windows | group_by | Needed |
|---|---|---|---|
| total | this week, last week, 2 weeks ago | none | yes |
| by service | the same 3 | SERVICE | yes |
| by charge type | the same 3 | RECORD_TYPE | no |
| settled charge type | settled days, same days last week | RECORD_TYPE | no |
| by usage type | this week, last week | USAGE_TYPE | no |
| month | month to date (first of this month to tomorrow), last month | none | only on month.from_day to month.to_day |

- A needed read that fails, returns no rows, or more than 2 rows for a total: unknown, naming the read and what came back.
- Charge type read failed: credits stay in and nothing is taken out ("credits included (charge type split unavailable)"). Settled read failed: a credit shrink is unconfirmed. Usage type read failed: no usage lead. Name each as Not read.
- Month, only on a run dated month.from_day to month.to_day and never for a past week: also cost_explorer_forecast from tomorrow to the first of next month, MONTHLY. Use it only with its 80% interval (lower and upper). No forecast or no interval: none shown, never a straight-line guess.

## 3. Take credits and fees out

From the charge type reads, for each week: credits = sum of credit rows (negative numbers), fees = sum of fee rows.

- Totals without credits: cur = this week total minus its credits; w1 and w2 the same. Every total below is without credits.
- fee_part1 = this week fees minus last week fees, fee_part2 = this week fees minus 2 weeks ago fees, each at least 0, and only in a fee week; otherwise 0.
- credit_part1 = this week credits minus last week credits, credit_part2 the same against 2 weeks ago, each at least 0. Services only; never on the total.
- Planned: p0, p1, p2 = the usd_per_week of planned spend lines in finops-weekly-values whose dates overlap this week, last week, 2 weeks ago; for a service its own lines, for the total every line. planned_part1 = p0 minus p1, planned_part2 = p0 minus p2, each at least 0. So from a line's second week a rise against last week counts in full.
- Floor F = the larger of rise.min_usd and rise.floor_share_pct% of w1. Services are judged only when this week or last week is at least F.

## 4. The rule, the same way every time

For the total and each judged service, with cur, w1, w2 its three weeks and P = rise.min_pct:

- d1 = cur minus w1, d2 = cur minus w2. a1 = d1 minus fee_part1 minus credit_part1 minus planned_part1, a2 = d2 minus fee_part2 minus credit_part2 minus planned_part2.
- up: a1 is at least F and at least P% of w1, and a2 is at least F and at least P% of w2.
- drift (not up): a1 above 0, w1 above w2, w1 minus w2 at least drift.persist_pct% of a1, a1 at least drift.persist_pct% of (w1 minus w2), a2 times 52 at least drift.min_annual_usd, a2 at least drift.min_pct% of w2, and a2 at least F.
- step (neither): a1 times 52 and a2 times 52 both at least drift.min_annual_usd. Details only.
- down: minus d1 at least F and at least P% of w1. Details only.
- A service whose name matches the fee names in a fee week is never up, drift or step.
- Kind, first match, where a part's size is its part1 plus part2: calendar fee (that fee-week service, or raw d1, d2 pass the up test, a1, a2 do not, and the fee part is the largest); planned (raw passes, adjusted does not, planned part at least credit part); credit change (raw passes, adjusted does not); new (w1 and w2 both 0); up 2 weeks in a row (up, and w1 minus w2 at least F and at least P% of w2); up this week; slow drift; step.
- pct = d1 / w1 times 100, "new" when w1 is 0. Annual = d2 times 52.

Credits, against the totals with credits in (net): net rise = net this week minus net last week, credit shrink = this week credits minus last week credits.

- shrank: the total is not up, net rise at least F and at least P% of net last week, credit shrink at least credits.min_share_pct% of net rise, the settled credit shrink at least F, and settled shrink times 7 / credits.settled_days at least credits.min_share_pct% of the full-week shrink.
- unconfirmed: the same without the settled tests, when the settled read failed. It still posts, because silence would hide a rise in the net bill.

Month: low = month to date plus forecast lower, high = month to date plus forecast upper. Counted when low minus last month is at least month.min_usd and at least month.min_pct% of last month.

Usage types: those that rose against last week by at least F and at least P%, largest first, at most movers.max_up. Leads only, never judged.

## 5. Verdict, first match wins

1. unknown: a needed read failed, or a skill line is wrong.
2. post: any reason holds: the total up; a service up; the total or a service drift; credits shrank; credits unconfirmed; the month counted.
3. quiet.

Only the parts taken out in step 3 change a verdict; traffic and the step 7 leads never do.

## 6. Usage or rate (post only)

For the service you lead with, say which, from what you already read:

- rate, credits: credits shrank (bullet already says so).
- rate, coverage: possible when, account-wide, charge type Usage rose while DiscountedUsage plus SavingsPlanCoveredUsage fell by at least half that rise.
- usage: a usage type of that service is rising. Likely when it alone covers most of the rise, else possible. A NatGateway or EBS usage type belongs to EC2 - Other, not EC2 Compute.
- unknown when none was readable (the tool gives dollars, not quantities).

## 7. Likely cause from context (post only, stop at the first that explains it)

In this order, at most one call per tool and repository, all from w0 to end. Skip a source the values mark none.

1. AWS anomaly: cost_explorer_anomalies, max_results 10, same service: "AWS flagged it too". Possible; its root causes may not cover the whole change.
2. New infra: vcs_list_commits on each infrastructure repository in the values since w0, commits before end that add or resize a resource of that service; and cloudtrail_lookup_events for its create call (RunInstances, CreateNatGateway, CreateVolume, CreateDBInstance, CreateCluster). Likely when both agree, possible when one does.
3. Rightsizing merged: a commit in the rightsizing repository from the values, in the week, whose title starts with "Rightsize ". It raises or lowers workload requests, so nodes follow. Possible.
4. Deploys: get_cluster_changes on the catalogue cluster from the values, since_minutes from now back to w0, changes before end: a node group change or a new workload. Possible.
5. Traffic: the traffic query from the values as an instant query (start = end) at end and at w0. Requests up by at least the same percent as the cost: possible traffic growth, and say cost per million requests both weeks. The account holds other spend too, so never likely.

Nothing found: cause unknown. Timing alone is never confirmed. list_entities only names the owning service of a resource you found.

## Owners for the Next line

- A service rise or drift: that service's owner from the values, by service or team, never a person.
- Credits, refunds and discounts: the credits owner in the values. The month: that owner and the owners of what moved.
- Ask the three AWS weekly checkpoint questions: what drove it, how long will it last, was it planned and in the forecast?

## Show the working

Keep per row cur, w1, w2, d1, a1, a2, the fee, credit and planned parts, pct, annual, kind and tests passed. The lead goes in the message, the table on "details". Numbers that do not fit the rule: unknown, naming what was missing.

## What the tools cannot do (say so, do not work around it)

- No metric argument: never call the cost amortized, net or unblended.
- No filter: fee and credit changes are account-wide, taken out of every service; no environment, namespace or pod cost.
- No state between runs: "planned" is kept only as a planned spend line in finops-weekly-values.
- No Savings Plans or RI coverage tool and no owner tag key: no rate KPIs or allocation coverage.
