# aws-finops-weekly

Checks last week's AWS bill every Monday. It posts only when spend moved past both a dollar floor and a percent floor against both earlier weeks, after taking out credits, calendar fees and planned spend. The post says why, and who should answer.

A finding looks like this:

```
Cost moved | AWS 15 to 21 Nov: $8,420 vs $6,910 last week (21.9%), $6,850 2 weeks ago
- Amazon Bedrock: +$1,380 (412.0%, up this week) vs $335 last week, $310 2 weeks ago, about $55,000/yr | usage | likely new infra: a model endpoint added in acme/infrastructure
Next: AI team: what drove it, how long will it last, was it planned and in the forecast? Reply planned or look.
Cost Explorer default metric, credits apart, floors $100 (this week $100) and 40%, 2 provisional, read at 08:02 UTC.
```

A quiet week posts nothing. A week the agent could not read posts one **Unknown** line, so silence always means quiet.

## What it does

- Judges the last complete Sunday to Saturday week against the 2 weeks before, for the total and each service.
- Takes out credits, refunds and discounts, recurring fees on their calendar days, and the planned spend you list.
- Uses the AWS Cost Anomaly Detection default floors ($100 and 40%) and a slow-drift test for steady growth.
- On one week a month, checks the month to date plus the forecast's 80% interval against last month. With a monthly budget in your values, it checks the forecast against the budget every week.
- Reports cost per 1,000 requests against last week, and posts when it rose 20% or more while the total rose.
- Notes the share of spend without your cost allocation tag. A note only, never a post.
- When credits pay almost the whole bill, it judges usage before credits and says so.
- Says whether a rise is more use or a different rate, then looks for the likely cause: an AWS anomaly, new infrastructure in your repositories or CloudTrail, a merged rightsizing change, cluster changes, traffic.
- Names an owner by team, never a person. It never changes resources or buys commitments.

## What you need

| Need | Why |
|---|---|
| An AWS connection with Cost Explorer and CloudTrail | `cost_explorer_*`, `cloudtrail_lookup_events`. It reads the whole account the connection sees. |
| A code repository connection (GitHub or GitLab), optional | Finds new or resized infrastructure. |
| Kubernetes in the NOFire AI catalogue, optional | Node group and workload changes. |
| Prometheus metrics through Grafana, optional | The weekly request count, for cost per 1,000 requests. |
| A cost allocation tag activated in AWS Billing, optional | Tag coverage. |
| A schedule trigger | The weekly run. |

## Files

| File | Install as |
|---|---|
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/finops-weekly-checks/SKILL.md` | Skill |
| `skills/finops-weekly-values/SKILL.md` | Skill, with your values |
| `workflows/judge_cost_week.yaml` | Workflow |
| `workflows/judge_cost_week.cases.json` | Its test cases |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

## Workflows

| Workflow | Called when | Numbers come from |
|---|---|---|
| `judge_cost_week` | Twice per weekly run: once for the dates, once with the reads | The agent's Cost Explorer reads and your values |

The workflow is compute only: it reads nothing, and its cases test every rule and boundary. The agent never works out a date, a sum or a verdict itself. When the workflow is not offered to a run, the agent reads nothing and posts one line:

```
**Unknown** | FinOps weekly: the judge_cost_week workflow was not offered to this run, so nothing was read or judged. Next: NOFire AI support, with this run's time.
```

## Install

### With a coding agent (fastest)

Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to Claude Code, Cursor or another agent. Open this repository and ask:

```
Install the aws-finops-weekly template into my NOFire AI account.
Follow cost-optimization/aws-finops-weekly/README.md.
Ask me for each value you cannot find, and show me everything before you save it.
If a skill, workflow or agent with the same name already exists, stop and ask me. Never overwrite it.
```

The agent follows the steps below with the MCP tools. It saves nothing until you say yes.

**Name clash:** if your account already has a skill, workflow or agent with one of these names, stop. Never overwrite it: that changes the agents that use it. Rename the template's copy (for example add a `-v2` suffix, in the file and everywhere the spec names it), or ask the owner first.

### By hand

1. **Fill in your values.** Copy `skills/finops-weekly-values/SKILL.md` and replace every example value: the channel, the AWS connection, the monthly budget, the request count query, the tag key, the repositories to search, the catalogue cluster and the owners by service. Write none for a source you do not have. `nofire_list_tools` shows which connections offer the Cost Explorer tools.
2. **Create the workflow.** Create `judge_cost_week` from its `.yaml` file, then add its cases. Drop each case's `expect` field before you save it, run the cases, and compare the outputs with `expect`. Create it before the agent: a spec can only name a workflow that exists.
3. **Create the skills.** Create `sre-mindset` and `terse-voice` if your account does not have them yet, then `finops-weekly-checks` and `finops-weekly-values`.
4. **Create the agent** from `agent.md`. Add `team:` if your account uses teams.
5. **Test the draft** with each test in `tests/posts.md`.
6. **Publish** the agent in the NOFire AI dashboard.
7. **Add the trigger** on the agent page: a weekly schedule on Monday morning UTC, for example 08:00, with the scheduled run message from your values (`FinOps weekly scheduled run`), posting to your cost channel. Monday gives Cost Explorer a day to settle Saturday.

## Change it

- **Thresholds:** set them under "Changes to the method" in `finops-weekly-values`, as policy names and values (for example `rise_min_usd 250`). Defaults and their sources live in `finops-weekly-checks`.
- **Planned spend:** add a planned line in `finops-weekly-values` before a known rise; remove it after its dates.
- **Owners:** edit the owners list in `finops-weekly-values`.

After any change, publish the agent again.

## Upgrade

Replace `judge_cost_week` (save it as a new revision and run its cases), `finops-weekly-checks`, the shared skills and `agent.md` with the new release. Keep your `finops-weekly-values` and your `team:` line. Run the agent tests again, then publish.

## Limits

- The whole account the connection reads, by service. No cost per namespace, cluster or environment: the cost tool has no filter.
- The tool's default Cost Explorer metric only. No amortized or net views, and no Savings Plans or RI coverage.
- AWS only. No Azure or GCP.
- No memory between runs: a planned rise must be written into the values, or it posts again.
- Scheduled runs may not get workflows today. The agent then posts the one-line Unknown above instead of a verdict. A run started from a Slack message gets them.
- Credits that pay the whole bill make Cost Explorer read about $0 per service and per tag. The agent then judges the total before credits only, and tag coverage shows nothing.
- Cost per request covers the whole account, so other spend (staging, tooling) moves it too. It is a lead, never proof.
