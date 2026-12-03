# loki-log-optimiser

Finds the production log source worth cutting in Loki, and flags logs that hide a bug or leak a secret. Once a week, or when you ask, it ranks namespaces by lines per hour against last week, checks who reads the source, and proposes the smallest safe fix: one log level change from info to warn, behind an Approve button.

This is the skill-only template: the rule lives in a skill, not a workflow, so you can see both styles.

A finding looks like this:

```
Log cut | week to 2026-11-23: lower checkout from info to warn
- shop 41,200 lines/h, 18.4% of judged lines (last week 9.1%, 2.1x) | crossed 10% this week | not cited in 37 alert rules
Fix: info to warn on checkout, removes ~33,000 lines/h (~0.28 GB/day, estimate)
Next: approve or reject the pull request below, or reply "details".
```

Other findings come first, one line each:

```
Possible email in logs | shop/checkout: `order placed for email=<redacted>` | owner removes it from the code; rotate it if it is a credential
Bug | worker logs `failed to connect to payments: connection refused` 20,000 lines/h | the owning service fixes the cause; not a log cut
Log to metric | `order placed` 9,000 lines/h, counted on monitoring/dashboards/orders.json | owner adds a counter metric, then removes the line
```

A weekly run with nothing to change posts nothing.

## What it does

- Reads cluster-wide volume by namespace for this week, last week, the last day and the same day last week.
- Applies one fixed rule table: a source that crossed 10% of lines and grew 1.2x, a large steady source (monthly), growers and new sources (notes only), lines with no namespace label, and a sudden drop in total lines.
- Checks Loki's own discard counters for rate or stream limits.
- For each candidate: finds the top container, its level mix and top messages, and who reads it: alert rules and dashboards found by searching your repository, and investigations. If the search fails, it proposes nothing.
- Flags, whatever the volume:
  - **Possible secret:** a top message that looks like it carries an email, token, key, password or card number. The value is always shown as `<redacted>`.
  - **Bug:** one error message at 1,000 lines/h or more. A bug for its owner, never a cut.
  - **Log to metric:** a message a dashboard only counts, or a repeated status line. The fix is a counter metric in code.
- Proposes at most one pull request per run, for a workload whose level setting you listed. A person approves it, and a reviewer merges it.
- A day after the merge, checks the cut and its readers: `Cut`, `**Not cut**`, or `**Reader affected**` (reply `revert` to set the level back, behind Approve).
- Shows dollars only when you set a price per GB.
- Never touches warn, error, audit or security lines, never writes a collector drop rule, never raises a Loki limit.

## What you need

| Need | Why |
|---|---|
| Loki, reached through a Grafana connection | `log_message_counts` reads volume by label. |
| Loki's own metrics in Prometheus (optional) | Ingest bytes and discards. Without them, limits are "not checked". |
| Grafana alert rules (optional) | `grafana_list_alerts` shows who reads a source. |
| A gitops repository connection (GitHub or GitLab) | Reads level settings, searches dashboards and alert rules, proposes the change. |
| A schedule trigger | The weekly run. |

## Files

| File | Install as |
|---|---|
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/log-hygiene-checks/SKILL.md` | Skill |
| `skills/log-optimiser-values/SKILL.md` | Skill, with your values |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

No workflow: the rule table is in the skill. The check after a cut uses `schedule_check` and the skill's own rule, not `verify_after_merge`.

## Install

### With a coding agent (fastest)

Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to Claude Code, Cursor or another agent. Open this repository and ask:

```
Install the loki-log-optimiser template into my NOFire AI account.
Follow cost-optimization/loki-log-optimiser/README.md.
Ask me for each value you cannot find, and show me everything before you save it.
If a skill, workflow or agent with the same name already exists, stop and ask me. Never overwrite it.
```

The agent follows the steps below with the MCP tools. It saves nothing until you say yes.

**Name clash:** if your account already has a skill, workflow or agent with one of these names, stop. Never overwrite it: that changes the agents that use it. Rename the template's copy (for example add a `-v2` suffix, in the file and everywhere the spec names it), or ask the owner first.

### By hand

1. **Fill in your values.** Copy `skills/log-optimiser-values/SKILL.md` and replace every example value:
   - the Loki connection, the cluster selector and the namespace and container labels
   - the Loki metrics selector, or none
   - the gitops repository, and the paths that hold dashboards and alert rules
   - one line per workload whose log level the agent may lower: file, key and the restart it needs
   - the keep pattern for lines investigations read at info level
   - the price per GB, or none
2. **Create the skills.** Create `sre-mindset` and `terse-voice` if your account does not have them yet, then `log-hygiene-checks` and `log-optimiser-values`.
3. **Create the agent** from `agent.md`. Add `team:` if your account uses teams.
4. **Test the draft** with each test in `tests/posts.md`.
5. **Publish** the agent in the NOFire AI dashboard.
6. **Add the trigger** on the agent page: a weekly schedule, for example Mondays 08:00 UTC, posting to your platform channel.

## Change it

- **Thresholds:** set them under "Changes to the method" in `log-optimiser-values`. Defaults and the reason for each live in `log-hygiene-checks`.
- **Let it change another workload's level:** add a line under "Where a log level is set".
- **Never judge a namespace:** add it to the exempt namespaces in the values, or start a run with `keep: ns1, ns2`.

After any change, publish the agent again.

## Upgrade

Replace `log-hygiene-checks`, the shared skills and `agent.md` with the new release. Keep your `log-optimiser-values` and your `team:` line. Run the agent tests again, then publish.

## Limits

- `log_message_counts` reads at most 48 hours, and long cluster-wide reads fail. Volume is sampled one hour at a time (4 hours for each week, 2 for each day), so a short burst between samples can be missed.
- Only the top 50 namespaces and 5 candidates are read. A source below the top 50 last week is compared with an upper bound.
- No bytes per source: GB per day is lines times the average line size, an estimate.
- No tool gives Loki query stats, so "who reads it" comes only from searching your repository and investigations. Dashboards made in the Grafana UI are not found.
- The secret check looks at the top 5 messages per level, by judgment. It is not a pattern scanner.
- Not checked: Loki ruler rules outside the repository; label cardinality.
- Scheduled and delayed runs may not get every tool today. A run that cannot read says one `**Unknown**` line.
- The only proposed fix is a level change from info to warn on a workload you listed. Drop rules and sampling are written by a person.
- Built for Loki. Other log backends need a different template.
