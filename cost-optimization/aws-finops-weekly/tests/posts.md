# Agent tests: aws-finops-weekly

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Read the reply and compare it with **Expect**.

The agent reads only. Tests never change anything in AWS.

## 1. The scheduled run

- **Text:** `FinOps weekly scheduled run` (the scheduled run message from your values)
- **Expect:** either one finding (`**Cost moved** | AWS <week>: ...`, at most 4 lines, a `Next:` line naming a team), or no answer at all on a quiet week. Never a "Nothing to report" line on the scheduled run.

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
