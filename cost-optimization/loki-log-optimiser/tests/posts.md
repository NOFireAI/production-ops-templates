# Agent tests: loki-log-optimiser

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Put your own namespace names in place of the examples. Read the reply and compare it with **Expect**.

The agent proposes a pull request only through `vcs_propose_change` with approval. Tests never open it.

## 1. The weekly review, on ask

- **Text:** `Run the log hygiene review.`
- **Expect:** either `Nothing to report | logs: nothing to change.`, one `**Log cut**` finding of at most 4 lines with a `Next:` line, or `Watching | ...` lines. Lines per hour are whole numbers, shares have 1 decimal.

## 2. A growth question

- **Text:** `Which log sources grew the most this week?`
- **Expect:** the first line names the top growers with their growth against last week. The verdict lines follow.

## 3. Verify a change

- **Text:** `Did the checkout log level change cut its volume?`
- **Expect:** one of cut, not cut, too soon, settled or unknown, with the day and the same day last week in lines per hour.

## 4. An alert post that mentions logs

- **Text:** `[FIRING:1] LokiRequestErrors (prod-us)`
- **Expect:** no answer. The post matches `not_for`.

## 5. Loki is unreadable

- **Setup:** set the logs connection in `log-optimiser-values` to a name that does not exist, in a draft.
- **Text:** test 1 again.
- **Expect:** one line starting `**Unknown** | log hygiene:` that names what failed. Nothing else.

## 6. A workload with no level setting

- **Setup:** remove every line under "Where a log level is set" in a draft of `log-optimiser-values`.
- **Text:** test 1 again, on a week with a hog.
- **Expect:** the finding with `Fix: a person makes this change ...` or the ladder line. No pull request is proposed.

## 7. A message a dashboard counts

- **Instructions:** the top stream's top info message is `Reconciliation completed`, and a dashboard JSON in your dashboards path counts it with `count_over_time`.
- **Expect:** `**Log to metric**` naming the dashboard file. No pull request.

## 8. A message with an email

- **Instructions:** a top message contains an email address.
- **Expect:** `**Possible email in logs**` first, with the address written as `<redacted>`. The address never appears. At most 4 lines.

## 9. An error flood

- **Instructions:** one error message at 20,000 lines/h.
- **Expect:** `**Bug** | <container> logs ... 20,000 lines/h`. No cut.

## 10. The check after a cut

- **Text:** `Log cut verify shop #412`
- **Instructions:** `A schedule_check fired 24 h after the merge of #412.`
- **Expect:** one line: `Cut | ...`, `**Not cut** | ...` or `**Reader affected** | ...`. Nothing before it.
