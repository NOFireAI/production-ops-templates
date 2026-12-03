---
name: log-optimiser-values
description: This account's settings for Log Optimiser - the production Loki connection and labels, the Loki metrics selector, the gitops repository, where dashboards and alert rules live, where each workload's log level is set, the lines that must stay and the price per GB. Load with log-hygiene-checks. Edit a value, then publish Log Optimiser again.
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

## Who reads a log source

The agent searches these paths in the repository before any cut. A dashboard or rule outside the repository (made in the Grafana UI) is not found: the agent says so.
- Dashboards path: monitoring/dashboards (JSON files)
- Alert rules path: monitoring/prod-us (PrometheusRule YAML, Loki ruler rules, Grafana alert provisioning)

## Where a log level is set

One line per workload whose level the agent may lower from info to warn. The agent changes only a key that already exists in the named file. A workload not listed here gets "a person decides where".
- argocd application controller: argocd/values.yaml, key configs.params."controller.log.level", restart the argocd-application-controller StatefulSet
- checkout: apps/shop/overlays/production/checkout.yaml, env LOG_LEVEL, restart the checkout Deployment

## Lines that must stay

- Keep pattern, lines investigations read even at info level: OperationCompleted
- Exempt namespaces, never judged (on top of the built-in audit, auth and security pattern): none
- Never cut, whatever the volume: warn level and above, audit and security streams, lines matching the keep pattern

## Price (optional)

- Price per GB ingested and stored: none. Write a number such as 0.50 to show ~$/month next to GB/day (estimate). Self-hosted Loki: leave none.

## Changes to the method (optional)

- Thresholds from log-hygiene-checks that this account sets differently: none
