# Changelog

## 0.2.0

We run each agent on our own production first. These are the fixes from those runs.

- `shared/workflows/verify_after_merge`: new. Judges a change after its pull request merges: keep, propose going back or unknown.
- `kubernetes-rightsizing-scout`: sizing moves to the `size_a_workload` workflow. Adds the check a day after the merge, dollars from Cost Explorer when credits do not cover the bill, and "saves a node". A workload with no memory limit keeps none.
- `slack-post-deploy-watch`: "roll back" reads the tag file whole and changes one field. A rollback is checked after it merges: Recovered, Not recovered (escalates once) or Unknown. Every link is a full pattern; the escalation post names the deploy time instead of a link it cannot build.
- `prometheus-alert-noise-triage`: a check the day after a noise fix: noise cut, still noisy, or propose going back with a "revert" reply. Suggests burn-rate SLO alerts for noisy threshold alerts on errors or latency, as a new rule file.
- `aws-finops-weekly`: the rule moves to the `judge_cost_week` workflow, which also gives the week. Adds cost per 1,000 requests, tag coverage, forecast against a budget, and a definition of "credits cover the bill".
- `cloudflare-bot-sentinel`: the rule moves to the `judge_bot_counts` workflow. Adds an allowlist. Suggests one time-boxed rule on one route, never an IP block.
- `loki-log-optimiser`: still the skill-only example. Checks who reads a stream before a cut, proposes log to metric, reports errors as bugs and possible secrets (redacted), keeps a never-cut list, and checks volume after a cut.
- Every agent: when a workflow is not offered to a run, it posts one Unknown line and reads nothing. Every unknown is one line.
- `get_past_investigation` replaces `nofire_get_investigation`.

Known limit: scheduled runs may not get their workflows on the platform today. The agent then posts its one Unknown line.

Tested: platform spec checks for every agent, skill checks for every changed skill, workflow cases on the platform, local checks. Not yet run on the generic files: the agent tests in `tests/posts.md`.

## 0.1.0

First release.

Tested: platform spec checks for all six agents, platform skill checks for every skill of the four newer templates and for `post-deploy-watch-values` (`post-deploy-checks`, `release-range`, `rightsizing-checks`, `rightsizing-scout-values` and the two shared skills had local checks only), local checks for every file, case M of `deploy_windows` and 3 of 7 cases of `prepare_rule_change` on the generic workflows. Not yet run: the agent tests in `tests/posts.md`, and the remaining workflow cases on the generic workflows.

- `slack-post-deploy-watch`: new. Workflow `deploy_windows` accepts any image tag shape (for example `main-1a2b3c4` or `v2.4.0`).
- `kubernetes-rightsizing-scout`: new.
- `loki-log-optimiser`: new.
- `aws-finops-weekly`: new.
- `prometheus-alert-noise-triage`: new. Workflow `prepare_rule_change` takes any rule repository. Optional issue-tracker check: add your tracker's tool and name it in the values.
- `cloudflare-bot-sentinel`: new.
- `shared/skills`: `sre-mindset`, `terse-voice`.
