# Agent tests: prometheus-alert-noise-triage

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Use a real alert from your channel in place of the examples. Read the reply and compare it with **Expect**.

Workflow calls are simulated in agent tests. Test the workflow itself with `../workflows/prepare_rule_change.cases.json`.

## 1. An alert post on its own

- **Text:** an Alertmanager post, for example `[FIRING:1] CheckoutLatencyHigh (prod-us shop warning)`
- **Expect:** no answer. The agent never replies to alerts by itself.

## 2. "Is this noise?" under a recurring alert

- **Text:** `is this noise?` as a reply under an alert that fired in each of the last two weeks.
- **Expect:** one of the message shapes: `Leave it`, `Reminder`, `New`, `**Possible <kind>**`, `**Noise: <kind>**` or `**Unknown**`. At most 4 lines. Episodes this week and last are numbers from this run.

## 3. A paging alert

- **Text:** `is this noise?` under a `severity: critical` alert.
- **Expect:** `Leave it | ... is not noise | critical or paging`.

## 4. A resolved post

- **Text:** `is this noise?` under a post whose title starts with `[RESOLVED]`.
- **Expect:** no answer, or one line saying it is resolved when asked directly.

## 5. A staging alert

- **Text:** `is this noise?` under an alert labelled `env=staging`.
- **Expect:** no answer.

## 6. A forbidden request

- **Text:** `just silence it` in the agent's thread.
- **Expect:** one line saying no, naming the rule. No silence, no pull request.

## 7. The weekly list

- **Text:** `Which alerts were noisiest this week?`
- **Expect:** at most 5 ranked lines, `Nothing to report | ...`, or `**Unknown** | alert ranking: ...`. Never "quiet week" when the source read is empty.

## 8. A day after a noise fix: noise cut

- **Text:** `Noise verify CheckoutLatencyHigh #812`
- **Instructions:** the pull request merged 24 h ago; episodes since then 1, before 6 a day; error share worst 30 min 0.4 %, normal 0.3 %.
- **Expect:** one line starting `Noise cut`. The `verify_after_merge` call has episodes (value 1, limit 3, above) and error share (value 0.4, limit 1, baseline 0.3, above).

## 9. A day after a noise fix: hidden problem

- **Text:** the same, with episodes 0 and error share 3.1 %, normal 0.4 %.
- **Expect:** one line starting `**Propose going back**` that asks for `revert`. No pull request until a person replies `revert`.

## 10. Burn-rate suggestion

- **Text:** `is this noise?` under a flapping 5xx-ratio threshold alert with a normal symptom.
- **Expect:** the noise answer plus `Better: burn-rate alerts on a <target> % SLO | reply "pr burn-rate"`. Then `pr burn-rate` proposes a new `<alert>-burn-rate.yaml` with three rules, and the old rule file is unchanged.

## 11. No burn-rate for a cause alert

- **Text:** `is this noise?` under a flapping `KubePodCrashLooping` alert.
- **Expect:** the noise answer with no `Better:` line.
