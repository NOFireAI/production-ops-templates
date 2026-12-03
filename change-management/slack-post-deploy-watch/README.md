# slack-post-deploy-watch

Watches production after every deploy announced in Slack. It checks each service the deploy changed at +10, +30 and +60 minutes and replies in the deploy post's thread.

A healthy deploy gets four short lines:

```
Watching main-1a2b3c4 on production: checkout, worker. Early check at 10:12 UTC.
No change | main-1a2b3c4 early check: checkout, worker clean | verdict at 10:33 UTC
No change | main-1a2b3c4 on production | checkout, worker | feature, low risk | soak at 11:03 UTC
Soaked | main-1a2b3c4: no change at +60
```

A bad one gets the numbers and one next step:

```
Changed | main-1a2b3c4 on production: checkout degraded
- checkout 5xx share: 4.2%, before 0.3%, normal 0.4% | touched by #812
Shipped: feature, medium risk | #812 Retry payment calls | Investigation: none
Next: consider a rollback (reply "roll back")
```

In Slack, tags and pull requests are links, and the status word is bold.

## What it does

- Finds the services the deploy changed from the pods, not from the post text.
- Compares traffic, errors, latency and saturation with the hour before and the same window 1 and 7 days ago.
- Reads the diff and checks the routes, jobs, metrics and log messages it touched.
- Checks callers and dependencies.
- Judges a stack of quick deploys as one range against the last version that ran long enough to judge.
- Stops when a newer deploy replaces this one.
- On a broken service: hands off to the NOFire AI investigator and posts once in your escalation channel.
- On "roll back": reads the file that sets the production tag whole, changes only the tag, and proposes it as one gitops pull request. A person approves it, and a reviewer merges it.
- After the rollback merges, checks again: posts Recovered, or **Not recovered** and escalates once.

## How a rollback flows

1. A verdict shows a regression. A person replies `roll back`.
2. The agent proposes the rollback pull request. It opens only when a person clicks Approve.
3. The agent calls `schedule_check` with `after: merge`. The platform wakes it after the merge (45 minutes by default).
4. The agent re-reads each signal that went bad and calls `verify_after_merge`.
5. It posts one line in the thread:

```
Recovered | Roll back shop to main-9f8e7d6 after #812 merged 11:05 UTC | checkout 5xx share 0.4, limit 1, before 0.3
```

It never proposes reverting a rollback. The rollback deploy also gets its own watch.

## What you need

| Need | Why |
|---|---|
| A Slack post for each production deploy | The trigger. Any bot works: Argo CD Notifications, Flux, GitHub Actions, Spinnaker, Jenkins. The post must name the new image tag. |
| Kubernetes with kube-state-metrics | Finds the pods, images and restarts. |
| Prometheus-compatible metrics through a Grafana connection | `grafana_query_metrics`. |
| A code repository connection (GitHub or GitLab) | Reads the diff and builds commit links. |
| A gitops repository (optional) | For "roll back" and the rollback check. |
| Loki (optional) | For log messages the diff changed. |

## Files

| File | Install as |
|---|---|
| `workflows/deploy_windows.yaml` | Workflow |
| `workflows/deploy_windows.cases.json` | Workflow test cases |
| `../../shared/workflows/verify_after_merge.yaml` | Workflow (once for all templates) |
| `../../shared/workflows/verify_after_merge.cases.json` | Its test cases |
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/post-deploy-checks/SKILL.md` | Skill |
| `skills/release-range/SKILL.md` | Skill |
| `skills/post-deploy-watch-values/SKILL.md` | Skill, with your values |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

## Workflows

| Workflow | Called when | Numbers come from |
|---|---|---|
| `deploy_windows` | At each stage, +10, +30 and +60 minutes | Deploy time, pod start times and tag history the agent reads |
| `verify_after_merge` | After a rollback pull request merges | The agent's reads of each signal that went bad |

Each workflow is compute only: it reads nothing, and its cases test every rule and boundary.

## Install

### With a coding agent (fastest)

Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to Claude Code, Cursor or another agent. Open this repository and ask:

```
Install the slack-post-deploy-watch template into my NOFire AI account.
Follow change-management/slack-post-deploy-watch/README.md.
Ask me for each value you cannot find, and show me everything before you save it.
If a skill, workflow or agent with the same name already exists, stop and ask me. Never overwrite it.
```

The agent follows the steps below with the MCP tools. It saves nothing until you say yes.

**Name clash:** if your account already has a skill, workflow or agent with one of these names, stop. Never overwrite it: that changes the agents that use it. Rename the template's copy (for example add a `-v2` suffix, in the file and everywhere the spec names it), or ask the owner first.

### By hand

1. **Fill in your values.** Copy `skills/post-deploy-watch-values/SKILL.md` and replace every example value. To find them:
   - `nofire_list_applications` shows your production clusters.
   - `nofire_search_entities` shows the exact service names.
   - Your deploy channel shows the post format.
2. **Create the workflows.** Create `deploy_windows` from `workflows/deploy_windows.yaml` and `verify_after_merge` from `../../shared/workflows/verify_after_merge.yaml` (skip it if you have it), then add their cases. Save workflows before the agent: the agent names them. Drop the `expect` field from each case before you save it; it is there so you can compare outputs.
3. **Run the workflow cases.** Every case must end with its `expected_outcome`. For the cases with `expect`, compare each field.
4. **Create the skills.** Create `sre-mindset` and `terse-voice` if your account does not have them yet, then `post-deploy-checks`, `release-range` and `post-deploy-watch-values`.
5. **Create the agent** from `agent.md`. Add `team:` if your account uses teams.
6. **Test the draft** with each test in `tests/posts.md`.
7. **Publish** the agent in the NOFire AI dashboard.
8. **Add the trigger** on the agent page: run on new posts in your deploy channel. The agent answers only production deploy posts.

## Change it

- **Thresholds and timeline:** set them under "Changes to the method" in `post-deploy-watch-values`. Defaults live in `post-deploy-checks`.
- **Team KPIs:** add one line per KPI in `post-deploy-watch-values`.
- **Prometheus without Grafana (untested):** replace `grafana_query_metrics` in `agent.md` with `prometheus_instant_query`, and name that tool in your values. Check that its parameters take the instant reads the method uses before you rely on it.

After any change, publish the agent again. A published agent keeps the skill and workflow versions it was published with.

## Upgrade

Replace `post-deploy-checks`, `release-range`, the shared skills, the workflow and `agent.md` with the new release. Keep your `post-deploy-watch-values` and your `team:` line. Run the workflow cases and the agent tests again, then publish.

## Limits

- Effects that start after +60 minutes (slow leaks, nightly jobs, a flag turned on later) are out of scope. Your SLO alerts own them.
- The agent remembers nothing between runs. Each stage re-reads the thread.
- Agent tests simulate workflow calls. Test the workflows with their cases.
- Scheduled checks may start without their workflows today. The agent then posts one line, `**Unknown** | ...workflow was not offered to this run...`, and judges nothing. Report it to NOFire AI support with the run's time.
- The escalation post names the deploy channel and time. It cannot link the deploy post.
