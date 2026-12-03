# cloudflare-bot-sentinel

Watches the traffic that gets past Cloudflare to your production origin. Every hour it checks failed logins (401 and 403). Every week it checks probing, path scanning and scraping (403, 404 and one route growing), and reviews the Cloudflare rules changed that week. It posts only when a person should act, and suggests one Cloudflare rule as text.

A quiet hour is one line, or nothing:

```
Nothing to report | failed logins 18 in the hour to 10:00 UTC, normal 13 to 20, alert at 300
```

A finding has the numbers, where it lands and one suggestion:

```
Possible password or token guessing | hour to 03:00 UTC | new
Failed logins: 4,120 vs normally 22 | 6.1% of all requests, normally 0.1% | last 5 minutes at 3,960 an hour
Where: /oauth/token 3,870 | Cloudflare (may be sampled): 410 blocked on api.example.com | Investigation: none
Next: rate limit /oauth/token on api.example.com, 401 only, Block (429) at 20 per hour per IP, in Log for 24 hours first; undo by deleting the rule. Cannot see: who is behind it (network, user agent, bot score).
```

In Slack, routes are code and the status word is bold.

## What it does

- Compares each hour with the same hour yesterday and last week, and with 2 to 4 weeks ago when recent history looks like an attack.
- Fires only when the count passes a floor, a ratio over normal and a rise in its share of all traffic. A traffic rise alone never fires.
- Reports a pattern once, says when it grows or ends, and repeats it only in a daily reminder.
- Checks first for a release, a Cloudflare rule change, your own monitoring and customer integrations.
- Names the routes, the Cloudflare events and the top client IP's owner on a finding.
- Suggests one Cloudflare rule as text: a rate limit or challenge on one route and host, in Log for 24 hours first, with its rollback. Never a single-IP or IP-list block: IPs rotate, and one shared egress IP carries many real users.
- Never suggests a rule for anything on your allowlist (monitoring, your own egress, partners).
- After a person adds the rule, "rule added" and "check rule" show what it blocked.
- It never blocks, never changes Cloudflare and never pages.

## What you need

| Need | Why |
|---|---|
| Cloudflare in front of production, with a Cloudflare connection | Security events, edge traffic, audit log. |
| Prometheus-compatible request metrics through a Grafana connection | A request counter with status and route labels, for example the OpenTelemetry `http_server_request_duration_seconds_count`. 42 days of retention. |
| Kubernetes with kube-state-metrics | Spots a rollout in the same hour. |
| A code repository connection (optional) | Explains a route and links a release. |
| Two schedule triggers | Hourly and weekly runs. |

## Files

| File | Install as |
|---|---|
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/bot-sentinel-checks/SKILL.md` | Skill |
| `skills/bot-sentinel-values/SKILL.md` | Skill, with your values |
| `workflows/judge_bot_counts.yaml` | Workflow |
| `workflows/judge_bot_counts.cases.json` | Its test cases |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

## Workflows

| Workflow | Called when | Numbers come from |
|---|---|---|
| `judge_bot_counts` | Every hourly and weekly run; again when it asks for earlier windows | The agent's metric and Cloudflare reads and your values |

The workflow is compute only: it reads nothing, and its cases test every rule and boundary. The agent never works out a baseline, a threshold or a verdict itself. When the workflow is not offered to a run, the agent reads no counts and posts one line, plus the Cloudflare rule line on the weekly run when a rule changed:

```
**Unknown** | Bot Sentinel: the judge_bot_counts workflow was not offered to this run, so nothing was judged. Next: NOFire AI support, with this run's time.
```

## Install

### With a coding agent (fastest)

Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to Claude Code, Cursor or another agent. Open this repository and ask:

```
Install the cloudflare-bot-sentinel template into my NOFire AI account.
Follow security/cloudflare-bot-sentinel/README.md.
Ask me for each value you cannot find, and show me everything before you save it.
If a skill, workflow or agent with the same name already exists, stop and ask me. Never overwrite it.
```

The agent follows the steps below with the MCP tools. It saves nothing until you say yes.

**Name clash:** if your account already has a skill, workflow or agent with one of these names, stop. Never overwrite it: that changes the agents that use it. Rename the template's copy (for example add a `-v2` suffix, in the file and everywhere the spec names it), or ask the owner first.

### By hand

1. **Fill in your values.** Copy `skills/bot-sentinel-values/SKILL.md` and replace every example value: the services, the request counter and its labels, the Cloudflare zone and hosts, the allowlist, the code repository and the channel. `nofire_list_applications` shows your production clusters.
2. **Create the workflow.** Create `judge_bot_counts` from its `.yaml` file, then add its cases. Drop each case's `expect` field before you save it, run the cases, and compare the outputs with `expect`. Create it before the agent: a spec can only name a workflow that exists.
3. **Create the skills.** Create `sre-mindset` and `terse-voice` if your account does not have them yet, then `bot-sentinel-checks` and `bot-sentinel-values`.
4. **Create the agent** from `agent.md`. Add `team:` if your account uses teams.
5. **Test the draft** with each test in `tests/posts.md`.
6. **Publish** the agent in the NOFire AI dashboard.
7. **Add the triggers** on the agent page, both posting to your security channel:
   - hourly, at minute 3: "Run the hourly bot check."
   - weekly, Monday 08:03 UTC: "Run the weekly bot review."

## Change it

- **Floors and ratios:** set them under "Changes to the method" in `bot-sentinel-values`. Defaults and why live in `bot-sentinel-checks`. Run it in a quiet channel for 2 weeks before you tune them.
- **Services:** add or remove them in `$SEL` and the rollout check in your values.
- **Allowlist:** add your monitoring, office and CI egress, and partner IPs or CIDRs in `bot-sentinel-values` before the first run.
- **Prometheus without Grafana (untested):** replace `grafana_query_metrics` in `agent.md` with `prometheus_instant_query`, and name that tool in your values. Check that its parameters take the instant reads the method uses before you rely on it.

After any change, publish the agent again.

## Upgrade

Replace `judge_bot_counts` (save it as a new revision and run its cases), `bot-sentinel-checks`, the shared skills and `agent.md` with the new release. Keep your `bot-sentinel-values` and your `team:` line. Run the agent tests again, then publish.

## Limits

- It cannot see ASN, user agent, JA4, bot score or the account behind a failure. A pattern is at most "likely", so nothing pages.
- Cloudflare data may be sampled. The verdict uses origin metrics only.
- It remembers nothing between runs. Repeats are found from the metrics history, not from memory.
- It never writes Cloudflare: the Cloudflare tools are read-only. A person adds and removes rules.
- Cloudflare's client IPs are only for requests Cloudflare already blocked or challenged, never the IPs behind origin failures.
- Scheduled runs may not get workflows today. The agent then posts the one-line Unknown above instead of a verdict. A run started from a Slack message gets them.
- A scheduled run always posts its answer today, even "Nothing to report". The hourly trigger therefore posts one line every hour. Start with the weekly trigger, or send the hourly one to a channel nobody watches, until NOFire AI can skip quiet runs.
