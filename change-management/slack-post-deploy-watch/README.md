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
- On "roll back": proposes one gitops pull request. A person approves it, and a reviewer merges it.

## What you need

| Need | Why |
|---|---|
| A Slack post for each production deploy | The trigger. Any bot works: Argo CD Notifications, Flux, GitHub Actions, Spinnaker, Jenkins. The post must name the new image tag. |
| Kubernetes with kube-state-metrics | Finds the pods, images and restarts. |
| Prometheus-compatible metrics through a Grafana connection | `grafana_query_metrics`. |
| A code repository connection (GitHub or GitLab) | Reads the diff and builds commit links. |
| A gitops repository (optional) | For "roll back". |
| Loki (optional) | For log messages the diff changed. |

## Files

| File | Install as |
|---|---|
| `workflows/deploy_windows.yaml` | Workflow |
| `workflows/deploy_windows.cases.json` | Workflow test cases |
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/post-deploy-checks/SKILL.md` | Skill |
| `skills/release-range/SKILL.md` | Skill |
| `skills/post-deploy-watch-values/SKILL.md` | Skill, with your values |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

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
2. **Create the workflow.** Create `deploy_windows` from `workflows/deploy_windows.yaml`, then add the cases from `workflows/deploy_windows.cases.json`. Save the workflow before the agent: the agent names it. Drop the `expect` field from each case before you save it; it is there so you can compare outputs.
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
- Agent tests simulate workflow calls. Test the workflow with its cases.
