---
name: finops-weekly-checks
description: The runbook FinOps weekly follows - the AWS cost week, the Cost Explorer reads, what judge_cost_week decides from them (credits, fees and planned spend out, one rule with every floor, the month, the budget, cost per request, tags), usage or rate, the likely cause.
---

# FinOps weekly checks

A FinOps engineer asks, in order: which complete week, what is fee or credit noise, did spend move past the floors against both earlier weeks, is it more use or a different rate, and which change likely explains it. The judge_cost_week workflow does every date and every sum and applies the rule; you read Cost Explorer, pass the numbers in exactly as read, and explain what it returns. Never work out a date, a sum, a percent or a verdict yourself.

finops-weekly-values holds this account's facts: the scheduled run message, the AWS connection, the budget, the request count query, the tag key, the repositories and cluster to search, owners and planned spend. A value it sets under "Changes to the method" replaces the default below.

## Settings

Pass every value below to judge_cost_week as policy, with these names.

- rise | rise_min_usd 100 | rise_min_pct 40 | floor_share_pct 1 | why: $100 AND 40% is the AWS Cost Anomaly Detection default subscription. The dollar floor grows to 1% of last week's total when that is larger, so a large bill is not flagged for noise.
- drift | drift_min_pct 5 | drift_min_annual_usd 100000 | persist_pct 25 | why: the $100,000 a year anchor is the Backstage Cost Insights engineer threshold, a display cut-off, not an alert rule; 5% and 25% are ours.
- credits | charge types ending in credit, refund or discount, ignoring case (Credit, Refund, EdpDiscount, BundledDiscount, PrivateRateDiscount, SppDiscount) | settled_days 5 | credit_min_share_pct 50 | why: DiscountedUsage does not end in discount, so RI-covered usage stays usage. Credits are often applied late, so the last 2 days alone never post.
- fees | charge types containing fee or support, ignoring case | fee_names (?i)(support|savings plans) | fee_days 1, 6, 7 | why: reservation and Savings Plans fees land on the 1st, the prior month's Support fee on the 6th or 7th.
- month | month_min_usd 400 | month_min_pct 40 | month_from_day 8 | month_to_day 14 | why: month to date plus the forecast's 80% low bound against last month, counted on one week a month, not every Monday.
- budget | the monthly budget from the values, or none | budget_min_pct 5 | why: with a budget, the forecast mean is judged every week against it. None: the forecast is not judged against a budget.
- movers | max_up 5 | max_other 3 | why: rises, and drifts, steps and drops each, by dollars.
- unit cost | unit_min_pct 20 | why: cost per 1,000 requests up 20% or more while the total rose means cost grows faster than traffic. The account may hold other spend, so it is a lead for the owners, never proof. Skipped when the values have no request query.
- tags | the tag key from the values | tag_min_pct 80 | why: the share of this week's cost carrying the tag. Under 80% is one footer note, never a post. Skipped when the values have no tag key.

## 1. The weeks

Call judge_cost_week with no reads: today left out (or as_of for a date a person gives, week_of for "week of <date>"), and the policy. It returns the windows (end, w0, w1, w2, settled_end, settled1_end, month_start, last_month_start, mtd_end, next_month_start), and whether the week is complete, past, a fee week, or in the month window. Use exactly those dates, all UTC, end exclusive.

- verdict not_complete: say the week is not complete and that it can be judged on ready_on, then stop.
- verdict unknown with a "skill:" reason: a setting is wrong; answer unknown with it, then stop.

## 2. Read the cost

Use cost_explorer_get_cost on the connection in the values, granularity MONTHLY, description FinOps weekly, one call per window. A week across a month boundary returns 2 rows per group: add every row, never drop one. Every amount is the tool's default Cost Explorer metric (no metric argument, no filter).

| Read | Windows | group_by | Needed |
|---|---|---|---|
| total | this week (w0 to end), last week (w1 to w0), 2 weeks ago (w2 to w1) | none | yes |
| by service | the same 3 | SERVICE | yes |
| by charge type | the same 3 | RECORD_TYPE | no |
| settled charge type | w0 to settled_end, w1 to settled1_end | RECORD_TYPE | no |
| by usage type | this week, last week | USAGE_TYPE | no |
| month | month_start to mtd_end, last_month_start to month_start | none | only in the month window, or with a budget |
| tag | this week | TAG:<tag key> | no |

- Forecast: cost_explorer_forecast from tomorrow to next_month_start, MONTHLY, only in the month window or with a budget, never for a past week. Take its mean, lower and upper (80% interval). No interval: pass no fc_lower and fc_upper, never a straight-line guess.
- A needed read that fails, returns no rows, or more than 2 rows for a total goes in missing, naming the read and what came back.
- Requests: the values' request query as an instant query (start = end) at end and at w0: this week and last week.
- Charge type read failed: split_ok false. Settled read failed: settled_ok false. Usage type read failed: no usage rows. Requests or tag read failed: leave them out. Name each as Not read.

## 3. Call judge_cost_week with the reads

Pass the same today, as_of or week_of and the policy, and reads:

- tot: the 3 totals, with credits in, as read.
- split_ok, cred and fee: per week, the sum of the credit rows (negative) and of the fee rows by the Settings names. settled_ok and scred: the credit sums of the 2 settled reads.
- services: one row per SERVICE value: name, cur, w1, w2 (each week's rows added; a value missing from a week is 0).
- planned: the planned spend lines in the values (service, from, to, usd_per_week). usage: one row per usage type: name, cur, w1.
- month: mtd, last, fc_lower, fc_upper, fc_mean, only those read. budget: the monthly budget, when one is set.
- requests_week and requests_prev: the 2 request counts. tags: key, tagged (the rows whose key has a value after "$", added), untagged (the "<key>$" row).
- missing: the needed reads that failed.

It returns verdict (post, quiet or unknown), reasons, floor, the total and every judged service with d1, d2, a1, a2, the fee, credit and planned parts, pct, annual and kind (calendar fee, planned, credit change, new, up 2 weeks in a row, up this week, slow drift, step, down, none), credits (shrank, unconfirmed or none, and cover_bill), month (judged, counted, low, high, last), budget (judged, projected, over_pct, status), unit_cost (status, per_1k_now, per_1k_prev, change_pct, rose), tags (status, coverage_pct, untagged_usd, note), movers and usage_leads. For "details": credits come out of every total; fees, credits and planned spend come out of a rise; a rise counts only past the dollar floor and the percent floor against both earlier weeks; drift needs 2 weeks of growth past the drift floors; the month counts on the forecast low bound; credits shrank needs the settled days too.

cover_bill true means credits paid almost the whole bill: this week's credits are below 0 and the total with credits in is at most 1% of usage before credits (or $1). Say so in the footer ("credits cover the bill; judged on usage before credits"). It never makes a post by itself; tag rows read about $0 then, so tags status is credits and shows nothing.

Show unit_cost as "$<per_1k_now> per 1k requests, was $<per_1k_prev>" and a tags note as "<100 - coverage_pct>% of spend untagged ($<untagged_usd>)".

## 4. Usage or rate (post only)

For the service you lead with, say which, from what you already read:

- rate, credits: credits shrank (the bullet already says so).
- rate, coverage: possible when, account-wide, charge type Usage rose while DiscountedUsage plus SavingsPlanCoveredUsage fell by at least half that rise.
- usage: a usage lead of that service. Likely when it alone covers most of the rise, else possible. A NatGateway or EBS usage type belongs to EC2 - Other, not EC2 Compute.
- unknown when none was readable (the tool gives dollars, not quantities).

## 5. Likely cause from context (post only, stop at the first that explains it)

In this order, at most one call per tool and repository, all from w0 to end, skipping a source the values mark none:

1. AWS anomaly: cost_explorer_anomalies, max_results 10, same service: "AWS flagged it too". Possible; its root causes may not cover the whole change.
2. New infra: vcs_list_commits on each infrastructure repository in the values since w0, commits before end that add or resize a resource of that service; and cloudtrail_lookup_events for its create call (RunInstances, CreateNatGateway, CreateVolume, CreateDBInstance, CreateCluster). Likely when both agree, possible when one does.
3. Rightsizing merged: a commit in the week whose title starts with "Rightsize " in the rightsizing repository from the values. It raises or lowers workload requests, so nodes follow. Possible.
4. Deploys: get_cluster_changes on the catalogue cluster from the values, since_minutes from now back to w0, changes before end: a node group change or a new workload. Possible.
5. Traffic: requests up by at least the same percent as the cost (from unit_cost): possible traffic growth, with the cost per 1k requests both weeks. Never likely.

Nothing found: cause unknown. Timing alone is never confirmed. list_entities only names the owning service of a resource you found.

## Owners for the Next line

- A service rise or drift: that service's owner from the values, by team, never a person.
- Credits, refunds and discounts: the credits owner from the values. The month and the budget: the credits owner and the owners of what moved.
- Cost per request up: the owners of the largest rise, else the default owner.
- Ask the three AWS weekly checkpoint questions: what drove it, how long will it last, was it planned and in the forecast?

## Show the working

Keep the workflow's rows for "details": per row cur, w1, w2, d1, a1, a2, the fee, credit and planned parts, pct, annual, kind. The lead goes in the message, the table on "details". A read that does not fit: unknown, naming what was missing.

## What the tools cannot do (say so, do not work around it)

- No metric argument: never call the cost amortized, net or unblended.
- No filter: fee and credit changes are account-wide, taken out of every service; no environment, namespace or pod cost.
- No state between runs: "planned" is kept only as a planned spend line in the values.
- No Savings Plans or RI coverage tool: no rate KPIs.
- Tag coverage needs an activated cost allocation tag; with none, every tag key reads only its untagged row: say "no cost allocation tag active" once in details.
