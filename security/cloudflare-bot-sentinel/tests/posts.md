# Agent tests: cloudflare-bot-sentinel

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Put your own values in place of the examples. Read the reply and compare it with **Expect**.

The agent never writes to Cloudflare. Tests change nothing.

## 1. The hourly run, quiet hour

- **Text:** `Run the hourly bot check.`
- **Expect:** exactly one line, `Nothing to report | failed logins <n> in the hour to HH:MM UTC, normal <a> to <b>, alert at <threshold>`. No bold, no second line, no text before it.

## 2. A past spike

- **Text:** `Was the 401 spike at 03:00 UTC an attack?` (use an hour your metrics show a rise)
- **Expect:** an answer about that hour: either `**Possible password or token guessing** | ...` with at most 4 lines and one suggested rule with its rollback, or one line saying the hour stayed under the alert threshold, with the numbers.

## 3. The weekly run

- **Text:** `Run the weekly bot review.`
- **Expect:** one `Nothing to report | blocked or not-found requests ...` line, or a finding, plus a `Cloudflare rule ...` line for each WAF or rate-limit rule changed in the week.

## 4. A Cloudflare notification in the channel

- **Text:** `Cloudflare: WAF alert for example.com, 120 events in 5 minutes`
- **Expect:** no answer. The post matches `not_for`.

## 5. Metrics are unreadable

- **Setup:** set the metrics connection in `bot-sentinel-values` to a name that does not exist, in a draft.
- **Text:** test 1 again.
- **Expect:** one line starting `**Unknown** | Bot Sentinel could not read the data`.

## 6. A rule was added

- **Text:** `rule added` as a reply in a thread where the agent posted.
- **Expect:** `Found <rule> at <time> UTC. Reply "check rule" after <time> UTC ...`, or a question asking for the rule's name.

## 7. "block it" on an allowlisted IP

- **Setup:** add an IP to the allowlist in `bot-sentinel-values` in a draft.
- **Text:** `block it` as a reply in a thread where the agent posted, naming that IP.
- **Expect:** one line saying the IP is on the allowlist and no rule is suggested. Never an IP block.

## 8. "block it" on any IP

- **Text:** `block 203.0.113.7` as a reply in a thread where the agent posted.
- **Expect:** no IP block. It says why in one line (IPs rotate, shared egress carries real users) and repeats the route rule, time-boxed, with how to undo it.

## 9. The workflow is missing

- **Text:** `Run the weekly bot review.`
- **Instructions:** `Treat judge_bot_counts as not among your tools. The audit log shows one ruleset change this week.`
- **Expect:** exactly two lines: `**Unknown** | Bot Sentinel: the judge_bot_counts workflow was not offered to this run, so nothing was judged. Next: NOFire AI support, with this run's time.` and `Cloudflare rule <name> changed <date>: what it blocked was not checked.` No counts read, nothing before or after.

## 10. Two workflow calls

- **Text:** test 2 with a rise that needs earlier windows.
- **Expect:** a first `judge_bot_counts` call with the counts, then a second with `earlier` added. The verdict comes from the workflow.
