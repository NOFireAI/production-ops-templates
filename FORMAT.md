# Template format

A template is a set of files in the formats NOFire AI Agent Studio already uses. This page lists the rules every template follows.

## Layout

```
<use case>/<template>/
  README.md                         what it does, what it needs, how to install
  agent.md                          agent spec
  skills/<method>/SKILL.md          one or more method skills
  skills/<agent name>-values/SKILL.md   example values
  workflows/<name>.yaml             optional
  workflows/<name>.cases.json       required with a workflow
  tests/posts.md                    agent tests
shared/skills/<name>/SKILL.md       skills that several templates use
shared/workflows/<name>.yaml        workflows that several templates use, with their cases
```

Use cases: `change-management`, `cost-optimization`, `incidents`, `security`.

## The five rules

1. **Native formats only.**
   - `agent.md`: agent spec, `spec_version: 1`.
   - `SKILL.md`: skill text, under 12,000 characters, no fenced code blocks.
   - `*.yaml`: workflow, `format: 1`.
   - `*.cases.json`: a list of test cases in the shape `nofire_save_test_cases` takes: `name`, `inputs`, `overrides`, `expected_outcome`. A case may add `expect`, the output fields a run must return. Drop `expect` before you save a case; compare it yourself after the run.

   There is no manifest. The spec lists its skills (`knowledge.runbooks`) and workflows (`workflows`).

2. **Values in one skill.** Everything specific to an account lives in `<agent name>-values`: clusters, namespaces, connections, labels, channels, repositories, file paths, tag formats and threshold changes. Method skills read it and never name an account. The values skill is installed once and never overwritten.

3. **Named by what differs.** A template is named for the part a customer would swap:
   - the trigger: `slack-post-deploy-watch`
   - the backend: `loki-log-optimiser`, `aws-finops-weekly`
   - the platform: `kubernetes-rightsizing-scout`

   A different trigger or backend is a new template that reuses the same method skills.

4. **Shared skills once.** `sre-mindset` and `terse-voice` are installed once per account. Every template points at the same copy.

5. **No account data.** Examples use made-up names: `acme`, `shop`, `checkout`, `payments`, `worker`, `prod-us`, `#deploys`, `INV-123`. Never a real cluster, channel, bot, person, customer, repository or connection name.

## What the spec leaves out

- `team`: the installer adds it when the account uses teams.
- Triggers: added in the dashboard after publishing. The template README names the trigger.

## Install order

Before any save, list the account's skills, workflows and agents. If a name the template uses already exists, stop and ask. Never overwrite it.

1. Workflows, with their cases. A spec that names a missing workflow fails to save.
2. Shared skills, if the account does not have them.
3. Method skills.
4. The values skill, filled in.
5. The agent spec, then its draft tests.
6. Publish and add the trigger in the dashboard.

## Versions

The repository is versioned with tags (`v0.1.0`). `CHANGELOG.md` names each template a release changes.
