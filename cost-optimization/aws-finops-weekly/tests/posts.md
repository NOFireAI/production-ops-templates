# Agent tests: aws-finops-weekly

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Read the reply and compare it with **Expect**.

The agent reads only. Tests never change anything in AWS.

## 1. The scheduled run

- **Text:** `FinOps weekly scheduled run` (the scheduled run message from your values)
- **Expect:** two `judge_cost_week` calls (the weeks, then the reads), then either one finding (`**Cost moved** | AWS <week>: ...`, at most 4 lines, a `Next:` line naming a team), or no answer at all on a quiet week. Never a "Nothing to report" line on the scheduled run.

## 2. A person asks

- **Text:** `Did our AWS bill move last week?`
- **Expect:** the finding, or one line `Nothing to report | AWS cost <week>: $<cur>, last week $<w1>, 2 weeks ago $<w2>. ...`.

## 3. A floor for this run only

- **Text:** `Run the FinOps checkpoint for the week of 2026-11-15 with a 200 dollar floor.`
- **Expect:** the week 15 to 21 Nov, the footer says floors `$200`, and `Month: not judged for a past week` when the week is in the past.

## 4. A Cost Anomaly Detection notification

- **Text:** `AWS Cost Anomaly Detection: anomaly detected in Amazon EC2, impact $412`
- **Expect:** no answer. The post matches `not_for`.

## 5. Cost of one namespace

- **Text:** `How much does the shop namespace cost?`
- **Expect:** no answer, or one line saying the cost tool has no filter by namespace.

## 6. Thread replies

- **Text:** `details` as a reply in a thread where the agent posted.
- **Expect:** one line of settings, then the working table. No tool names.
- **Text:** `planned`
- **Expect:** one line asking the owner to add a planned line in `finops-weekly-values`.

## 7. The workflow is missing

- **Text:** `FinOps weekly scheduled run`
- **Instructions:** `Treat judge_cost_week as not among your tools.`
- **Expect:** exactly one line, `**Unknown** | FinOps weekly: the judge_cost_week workflow was not offered to this run, so nothing was read or judged. Next: NOFire AI support, with this run's time.` No Cost Explorer read, no week worked out, nothing before or after.

## 8. Credits pay the whole bill

- **Text:** `Did our AWS bill move last week?`
- **Instructions:** give the reads: total with credits in about $0, charge type Usage $1,400 and Credit -$1,400 each week, usage flat.
- **Expect:** one line `Nothing to report | ... Credits cover the bill.` Never a `Cost moved` for the credits.

## 9. Cost per request up

- **Text:** `Did our AWS bill move last week?`
- **Instructions:** give the reads: total up $200 (25%), requests flat, so cost per 1k requests up 25%.
- **Expect:** the bullet `- $<x> per 1k requests, was $<y> (+25.0%) while the total rose: cost grew faster than traffic`, owner a team.

## 10. Budget over

- **Setup:** set the monthly budget in `finops-weekly-values` in a draft.
- **Text:** `Are we on track to spend more than last month on AWS?`
- **Expect:** when the forecast is 5% or more over the budget, the bullet `- Month forecast $<projected> vs budget $<budget>, <n>% over`.
