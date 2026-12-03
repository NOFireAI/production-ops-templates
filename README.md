# NOFire AI production ops templates

Ready-made agents for production ops that install into NOFire AI Agent Studio. Each one is built from an agent we run on our own production: its spec, skills, workflows and tests, with our account details moved into one values skill.

## Why

Writing an agent that is quiet, correct and useful takes many rounds of testing. These templates hold what we learned:

- **Quiet by default.** A healthy run is one line, or nothing.
- **Numbers, not adjectives.** Every claim has a value and its normal.
- **One rule decides.** Judgment rules live in skills. Time arithmetic lives in tested workflows.
- **Writes wait for a person.** Every change is a pull request behind an Approve button.

## Templates

| Template | What it does | Trigger | Needs |
|---|---|---|---|
| [`slack-post-deploy-watch`](change-management/slack-post-deploy-watch/) | Checks each production deploy at +10, +30 and +60 minutes and says whether behavior changed | A deploy post in Slack | Kubernetes, Prometheus metrics through Grafana, a code repository |
| [`kubernetes-rightsizing-scout`](cost-optimization/kubernetes-rightsizing-scout/) | Compares CPU and memory requests with 14 days of usage and proposes one change | Weekly schedule | Kubernetes, Prometheus metrics through Grafana, a gitops repository |
| [`loki-log-optimiser`](cost-optimization/loki-log-optimiser/) | Finds the production log source worth cutting and proposes one info-to-warn level change | Weekly schedule | Loki through Grafana, a gitops repository |
| [`aws-finops-weekly`](cost-optimization/aws-finops-weekly/) | Checks last week's AWS bill against the 2 weeks before, after credits, fees and planned spend, and says why it moved and who should answer | Weekly schedule | AWS Cost Explorer and CloudTrail; optional code repository and metrics |
| [`prometheus-alert-noise-triage`](incidents/prometheus-alert-noise-triage/) | Answers "is this noise?" under a production alert with episode counts and past investigations, and proposes one rule fix | A person asks under an alert in Slack | Prometheus `ALERTS` through Grafana, alert rules in git, NOFire AI investigations |
| [`cloudflare-bot-sentinel`](security/cloudflare-bot-sentinel/) | Checks failed logins hourly and probing and scraping weekly at the production origin, and suggests one Cloudflare rule | Hourly and weekly schedules | Cloudflare, request metrics through Grafana, Kubernetes |

## Quick start

1. Connect the [NOFire AI MCP server](https://docs.nofire.ai/mcp/getting-started) to your coding agent (Claude Code, Cursor, Codex and others).
2. Clone this repository and open it in your agent:

   ```
   git clone https://github.com/NOFireAI/production-ops-templates.git
   ```

3. Ask:

   ```
   Install the slack-post-deploy-watch template into my NOFire AI account.
   Follow its README. Ask me for each value you cannot find,
   and show me everything before you save it.
   If anything with the same name already exists, stop and ask me.
   ```

4. Publish the agent and add its trigger in the NOFire AI dashboard. The MCP server cannot publish or add triggers.

Each template's README also has the steps by hand.

## How it works

Every fix follows one loop. A person approves each write.

1. The agent reads your data and calls a workflow. The workflow applies the rule and returns a verdict.
2. The agent proposes one fix as a pull request behind an Approve button.
3. A person approves. A reviewer merges.
4. `schedule_check` wakes the agent a day after the merge. The agent reads the same signals again.
5. `verify_after_merge` judges them. The agent posts **Keep** or **Propose going back** in its thread.

Rules live in compute-only workflows: they read nothing, and their test cases prove every boundary.

If a run does not get its workflow, the agent posts one **Unknown** line and changes nothing. Log Optimiser is the skill-only example: it shows the same loop without a workflow.

## How a template works

```
change-management/slack-post-deploy-watch/
  agent.md                                agent spec
  skills/post-deploy-checks/SKILL.md      the method
  skills/post-deploy-watch-values/SKILL.md   your account's values
  workflows/deploy_windows.yaml           tested time arithmetic
  workflows/deploy_windows.cases.json     its test cases
  tests/posts.md                          agent tests
shared/skills/                            used by every template
shared/workflows/                         used by several templates
```

- **Native files.** Every file is in the format Agent Studio already uses. Nothing to convert.
- **Your values in one skill.** The `*-values` skill holds your cluster, connections, channels and repositories. Upgrades never touch it.
- **Named by what differs.** A template's name says its trigger or backend: `slack-…`, `kubernetes-…`, `loki-…`.

Read [`FORMAT.md`](FORMAT.md) for the full rules.

## Upgrade

Pull the new release. Replace the method skills, workflows and `agent.md`. Keep your `*-values` skill. Run the tests, then publish again. See [`CHANGELOG.md`](CHANGELOG.md).

## Contributing

Read [`CONTRIBUTING.md`](CONTRIBUTING.md). Open an issue first to propose a template.

## Security

To report a vulnerability, email [security@nofire.ai](mailto:security@nofire.ai). Don't open a public issue for it.

## License

Apache License 2.0. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
