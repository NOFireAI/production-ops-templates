# kubernetes-rightsizing-scout

Compares the CPU and memory each production workload requests with what it used over 14 days. It speaks only when one change is worth a person's review, and proposes that change as a gitops pull request behind an Approve button.

A finding looks like this:

```
Oversized | shop, 14 days to 2026-11-23
- worker memory: request 2.00 GiB, max 0.61 GiB (week before 0.58 GiB) | set 720Mi | frees 2.58 GiB over 2 pods | internal
Why sized this way: origin: Raise worker memory for batch import (#341, merged 2026-03-02), single replica
Next: approve or reject the change below
```

A weekly run with nothing worth changing posts nothing. A day after an approved change merges, it posts one line in the same thread:

```
Keep | Rightsize worker after #412 merged 10:00 UTC | memory peak of request 0.62, limit 1
```

## What it does

- Reads 14 days of CPU, memory, restarts, OOMKilled and throttling per workload.
- Finds why each workload is sized as it is: the pull request that set the request, HPA, VPA, GOMEMLIMIT, an exclude marker.
- Applies one fixed rule (CPU p95 per pod with no margin; memory: highest use plus 15 percent, limit equal to request; the OOM bump and minimum history from the Kubernetes VPA recommender), with floors so small changes stay quiet.
- Holds a change when it would be risky: recent OOMKilled, throttling, an HPA on that resource, a recent request change, too little data.
- Ranks the candidates and proposes at most one change per run. It never merges, and never adds or removes a CPU limit.
- Shows dollars per month when you name a price source, split CPU and memory the OpenCost way. It says "saves a node" only when the change frees a whole node.
- Checks the change after it merges: OOMKilled, restarts, throttling and memory against the new request. It posts Keep, or proposes a revert behind Approve.

## How a change flows

1. The weekly run reads 14 days of usage and calls `size_a_workload`.
2. The agent proposes one pull request. It opens only when a person clicks Approve.
3. The agent calls `schedule_check` with `after: merge`. The platform wakes it after the merge.
4. The agent reads the signals since the merge and calls `verify_after_merge`.
5. It posts Keep, or Propose going back with a revert pull request behind Approve.

## What you need

| Need | Why |
|---|---|
| Kubernetes with kube-state-metrics and cAdvisor metrics | Usage, requests, limits, restarts, throttling. |
| Prometheus-compatible metrics through a Grafana connection | `grafana_query_metrics`. 14 days of retention. |
| A gitops repository connection (GitHub or GitLab) | Reads the resources file and proposes the change. |
| A schedule trigger | The weekly run. |
| AWS Cost Explorer (optional) | Dollars per month. |

## Files

| File | Install as |
|---|---|
| `../../shared/skills/sre-mindset/SKILL.md` | Skill (once for all templates) |
| `../../shared/skills/terse-voice/SKILL.md` | Skill (once for all templates) |
| `skills/rightsizing-checks/SKILL.md` | Skill |
| `skills/rightsizing-scout-values/SKILL.md` | Skill, with your values |
| `workflows/size_a_workload.yaml` | Workflow |
| `workflows/size_a_workload.cases.json` | Its test cases |
| `../../shared/workflows/verify_after_merge.yaml` | Workflow (once for all templates) |
| `../../shared/workflows/verify_after_merge.cases.json` | Its test cases |
| `agent.md` | Agent |
| `tests/posts.md` | Tests to run on the draft |

## Workflows

| Workflow | Called when | Numbers come from |
|---|---|---|
| `size_a_workload` | Once per run, with every workload | The agent's 14-day reads and your values |
| `verify_after_merge` | A day after an approved pull request merges | The agent's reads since the merge |

Each workflow is compute only: it reads nothing, and its cases test every rule and boundary. The agent does the reads and passes the numbers in.

## Install

### With a coding agent (fastest)

Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to Claude Code, Cursor or another agent. Open this repository and ask:

```
Install the kubernetes-rightsizing-scout template into my NOFire AI account.
Follow cost-optimization/kubernetes-rightsizing-scout/README.md.
Ask me for each value you cannot find, and show me everything before you save it.
If a skill, workflow or agent with the same name already exists, stop and ask me. Never overwrite it.
```

The agent follows the steps below with the MCP tools. It saves nothing until you say yes.

**Name clash:** if your account already has a skill, workflow or agent with one of these names, stop. Never overwrite it: that changes the agents that use it. Rename the template's copy (for example add a `-v2` suffix, in the file and everywhere the spec names it), or ask the owner first.

### By hand

1. **Fill in your values.** Copy `skills/rightsizing-scout-values/SKILL.md` and replace every example value: cluster, namespace, workloads, metrics connection, gitops repository, the file that holds the resource requests, the price source (or none) and the verify delay. `nofire_list_applications` shows your production clusters.
2. **Create the workflows.** Create `size_a_workload` and `verify_after_merge` from their `.yaml` files, then add their cases. Drop each case's `expect` field before you save it, run the cases, and compare the outputs with `expect`. Create workflows before the agent: a spec can only name a workflow that exists.
3. **Create the skills.** Create `sre-mindset` and `terse-voice` if your account does not have them yet, then `rightsizing-checks` and `rightsizing-scout-values`.
4. **Create the agent** from `agent.md`. Add `team:` if your account uses teams.
5. **Test the draft** with each test in `tests/posts.md`.
6. **Publish** the agent in the NOFire AI dashboard.
7. **Add the trigger** on the agent page: a weekly schedule, for example Mondays 08:00 UTC, posting to your platform channel.

## Change it

- **Thresholds:** set them under "Changes to the method" in `rightsizing-scout-values`. Defaults and their sources live in `rightsizing-checks`.
- **Hold a workload:** add the exclude marker comment next to it in the resources file.
- **Prometheus without Grafana (untested):** replace `grafana_query_metrics` in `agent.md` with `prometheus_instant_query`, and name that tool in your values. Check that its parameters take the instant reads the method uses before you rely on it.

After any change, publish the agent again.

## Upgrade

Replace `rightsizing-checks`, the shared skills and `agent.md` with the new release. Keep your `rightsizing-scout-values` and your `team:` line. Run the agent tests again, then publish.

## Limits

- Dollars need AWS Cost Explorer. Without a price source, or when credits pay the whole bill, it reports cores and GiB only.
- One change per run, and none within 14 days of another request change.
- Scheduled runs may start without their workflows today. The agent then posts one line, `**Unknown** | Rightsizing Scout: the size_a_workload workflow was not offered to this run...`, and sizes nothing. Report it to NOFire AI support with the run's time.
- Sandboxed runtimes (Kata Containers, gVisor, Firecracker-based runtimes) may not expose CFS throttling metrics (`container_cpu_cfs_*`). With a CPU limit and no throttling data, the rule holds every CPU decrease, so those workloads get memory changes only.
