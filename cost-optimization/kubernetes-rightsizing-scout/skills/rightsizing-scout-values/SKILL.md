---
name: rightsizing-scout-values
description: This account's settings for Rightsizing Scout - the production cluster and namespace, the workloads in scope, the metrics connection and labels, the gitops repository and resources file, the price source and the delay before the check after a merge. Load with rightsizing-checks. Edit a value, then publish Rightsizing Scout again.
---
# Rightsizing Scout values

These are the facts about this account that rightsizing-checks leaves out. When a value is missing or marked "none", the check that needs it answers "unknown" and names the value.

Installed from: production-ops-templates, kubernetes-rightsizing-scout. Upgrades replace the method skill, never this one.

## Production

- Cluster name in the NOFire AI catalogue (list_entities, get_entity_dependencies): prod-us
- Metrics tool: grafana_query_metrics, connection "Grafana production"
- Cluster label in PromQL: cluster="prod-us"
- Namespace: shop
- Workloads (containers) in scope: checkout, payments, cart, search, worker
- Containers never sized: istio-proxy, linkerd-proxy, any init container
- Never read these (staging or other environments): "Grafana staging"

## Gitops

- Repository: https://github.com/acme/gitops, branch main (pull requests at /pull/<n>)
- File with the production resource requests and limits: apps/shop/overlays/production/kustomization.yaml
- Also search that file for: HorizontalPodAutoscaler, VerticalPodAutoscaler, GOMEMLIMIT, kind: Job
- Exclude marker: a comment "rightsizing-scout: exclude" next to a workload holds it
- Deploy tool that applies a merged change: Argo CD

## Prices (optional)

- Price source: AWS Cost Explorer, connection "AWS billing". Write none to show cores and GiB only.
- AWS credits that pay the whole bill make Cost Explorer read 0 per instance type: dollars then stay hidden, which is correct.

## After a merge

- Verify delay: 1440 minutes after the merge (at most 1440)

## Changes to the method (optional)

- Thresholds from rightsizing-checks that this account sets differently, as size_a_workload policy fields: none
