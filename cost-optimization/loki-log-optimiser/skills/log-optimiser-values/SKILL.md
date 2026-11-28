---
name: log-optimiser-values
description: This account's settings for Log Optimiser - the production Loki connection and labels, the Loki metrics selector, the gitops repository, where each workload's log level is set, and the lines investigations read. Load with log-hygiene-checks. Edit a value, then publish Log Optimiser again.
---
# Log Optimiser values

These are the facts about this account that log-hygiene-checks leaves out. When a value is missing or marked "none", the check that needs it answers "unknown" and names the value.

Installed from: production-ops-templates, loki-log-optimiser. Upgrades replace the method skill, never this one.

## Production logs

- Logs tool: log_message_counts, connection "Grafana production". Pass it on every read: without it the tool may pick another Loki.
- Cluster stream selector: {cluster="prod-us"}
- Namespace label: namespace
- Container label: container
- Never read these (staging or other environments): "Loki staging"

## Loki's own metrics

- Metrics tool: grafana_query_metrics, connection "Grafana production"
- Selector for Loki's distributor and discard metrics: cluster="prod-us"
- No Loki metrics: write none. Limits are then "not checked".

## Gitops

- Repository: https://github.com/acme/gitops, branch main
- Pull request title prefix (the agent finds its own changes by it, never change it after the first run): "Log Optimiser: "

## Where a log level is set

One line per workload whose level the agent may lower from info to warn. The agent changes only a key that already exists in the named file. A workload not listed here gets "a person decides where".
- argocd application controller: argocd/values.yaml, key configs.params."controller.log.level", restart the argocd-application-controller StatefulSet
- checkout: apps/shop/overlays/production/checkout.yaml, env LOG_LEVEL, restart the checkout Deployment

## Lines that must stay

- Keep pattern, lines investigations read even at info level: OperationCompleted
- Exempt namespaces, never judged (on top of the built-in audit, auth and security pattern): none

## Changes to the method (optional)

- Thresholds from log-hygiene-checks that this account sets differently: none
