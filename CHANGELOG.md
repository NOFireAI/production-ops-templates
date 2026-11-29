# Changelog

## Unreleased

- `shared/workflows/verify_after_merge`: new. Judges a change after its pull request merges: keep, propose going back or unknown.
- `kubernetes-rightsizing-scout`: new workflow `size_a_workload`.
- `aws-finops-weekly`: new workflow `judge_cost_week`.
- `cloudflare-bot-sentinel`: new workflow `judge_bot_counts`.
- The agents and skills still do this math themselves. The next release switches them to the workflows.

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
