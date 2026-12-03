# prometheus-alert-noise-triage

Answers "is this noise?" under a production alert. It counts the alert's episodes over two weeks, reads earlier investigations, names the kind of noise, and proposes one fix behind an Approve button. It never replies to an alert by itself.

A known-noise answer looks like this:

```
Noise: flapping | likely | 9 episodes this week, 7 last week (floor 3), mean 2.4 min | INV-123, INV-131 found no customer impact
Rule: monitoring/prod-us/checkout-rules.yaml:42 | for: 2m
Fix: for: 10m | Approve below
```

A real alert gets one line:

```
Leave it | CheckoutDown is not noise | critical or paging
```

In Slack, files and investigations are links, and the status word is bold.

## What it does

- Finds where the rule lives: PrometheusRule YAML in gitops, Terraform, or Grafana provisioning.
- Reads the `ALERTS` series: episodes and firing minutes this week and last, whether the post is a re-send, whether other alerts fire at the same time.
- Reads earlier NOFire AI investigations of the same alert: did anyone find customer impact?
- Applies one fixed rule to name the kind: flapping, duplicate, reminder spam, too tight, cause-based with no user symptom, or wrong SLI.
- Proposes the smallest fix:
  - lengthen `for:` as a pull request at once
  - for a threshold or a demotion, asks a person for the value
  - for files it cannot safely edit, gives the exact edit
- A day after the fix merges, checks it: did the noise drop, and did the user symptom stay normal? It posts one line: `Noise cut`, `**Still noisy**` (with the next fix), or `**Propose going back**` (reply `revert` to undo it behind Approve).
- For a noisy threshold on an error ratio or latency, suggests multiwindow burn-rate alerts on your SLO. Reply `pr burn-rate` to get a new rule file. The old rule stays until a person removes it. Never for cause alerts such as crash loops or disk.
- Notes a rule with no runbook link.
- On request, ranks the noisiest alerts of the week.

It never silences, deletes a rule, touches paging routes or relaxes an SLO alert.

## Workflows

| Workflow | Called when | Numbers come from |
|---|---|---|
| `prepare_rule_change` | Known noise, before the pull request | The rule file the agent reads whole |
| `verify_after_merge` (shared) | 24 h after the fix merges | Episodes and symptom reads since the merge |

## What you need

| Need | Why |
|---|---|
| Prometheus or Mimir with the `ALERTS` series, through a Grafana connection | Episode history. `grafana_query_metrics`, `grafana_list_alerts`. |
| Alert rules in git (GitHub or GitLab connection) | Finds the rule and proposes the change. |
| NOFire AI investigations of past alerts | The evidence floor: at least 2 earlier investigations with no customer impact before it calls anything noise. |
| Alert posts in a Slack channel | Where people ask. |
| An issue tracker tool (optional) | Checks for an open incident on the service. |

## Files

| File | Install as |
|---|---|
| `workflows/prepare_rule_change.yaml` | Workflow |
| `workflows/prepare_rule_change.cases.json` | Workflow test cases |
| `../../shared/workflows/verify_after_merge.yaml` | Workflow (once for all templates) |
| `../../shared/workflows/verify_after_merge.cases.json` | Workflow test cases |
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/alert-noise-runbook/SKILL.md` | Skill |
| `skills/alert-noise-triage-values/SKILL.md` | Skill, with your values |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

## Install

### With a coding agent (fastest)

Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to Claude Code, Cursor or another agent. Open this repository and ask:

```
Install the prometheus-alert-noise-triage template into my NOFire AI account.
Follow incidents/prometheus-alert-noise-triage/README.md.
Ask me for each value you cannot find, and show me everything before you save it.
If a skill, workflow or agent with the same name already exists, stop and ask me. Never overwrite it.
```

The agent follows the steps below with the MCP tools. It saves nothing until you say yes.

**Name clash:** if your account already has a skill, workflow or agent with one of these names, stop. Never overwrite it: that changes the agents that use it. Rename the template's copy (for example add a `-v2` suffix, in the file and everywhere the spec names it), or ask the owner first.

### By hand

1. **Fill in your values.** Copy `skills/alert-noise-triage-values/SKILL.md` and replace every example value: alert channel, cluster label and value, metrics connection, where rules live, symptom queries, SLO targets. `nofire_list_applications` shows your production clusters.
2. **Create the workflows.** Create `prepare_rule_change` and, if your account doesn't have it yet, `verify_after_merge`, each with its cases. Save the workflows before the agent: the agent names them. Drop the `expect` field from each case before you save it.
3. **Run the workflow cases.** Every case must end with its `expected_outcome`. For the cases with `expect`, compare each field.
4. **Create the skills.** Create `sre-mindset` and `terse-voice` if your account does not have them yet, then `alert-noise-runbook` and `alert-noise-triage-values`.
5. **Create the agent** from `agent.md`. Add `team:` if your account uses teams.
6. **Test the draft** with each test in `tests/posts.md`.
7. **Publish** the agent in the NOFire AI dashboard.
8. **Add the trigger** on the agent page: run on new messages in your alert channel. The agent answers only questions addressed to it.

## Change it

- **Rule locations, symptom queries, staging markers:** in `alert-noise-triage-values`.
- **Open-incident check:** add your issue tracker's list tool to `agent.md`, and name it under "Incidents" in the values with how to search.
- **Thresholds:** the floors and their sources live in `alert-noise-runbook` under "Settings".
- **Prometheus without Grafana (untested):** replace `grafana_query_metrics` in `agent.md` with `prometheus_instant_query`, and name that tool in your values. Check that its parameters take the instant reads the method uses before you rely on it.

After any change, publish the agent again. A published agent keeps the skill and workflow versions it was published with.

## Upgrade

Replace `alert-noise-runbook`, the shared skills, the workflow and `agent.md` with the new release. Keep your `alert-noise-triage-values` and your `team:` line. Run the workflow cases and the agent tests again, then publish.

## Limits

- Known noise needs at least 2 earlier investigations with no customer impact. Without them the answer is "possible", and nothing is proposed.
- Only PrometheusRule-style YAML gets a pull request. Terraform, Alertmanager config and Grafana-managed rules get an exact edit for a person.
- Too tight and duplicate are unsourced rules of thumb; the team confirms them.
- The agent remembers nothing between runs. The day-after check reads its numbers again from the thread and the metrics.
- The check after a merge needs `schedule_check` to wake the agent after the merge. If the pull request is closed without merging, no check runs.
- Scheduled and delayed runs may not get workflows today. The agent then answers one `**Unknown**` line instead of guessing.
- Burn-rate rules need a histogram bucket at the latency threshold, or an error and a total counter of one metric family.
