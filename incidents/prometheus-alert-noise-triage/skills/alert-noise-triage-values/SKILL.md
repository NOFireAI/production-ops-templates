---
name: alert-noise-triage-values
description: This account's settings for Alert noise triage - the alert channel and bots, the production cluster label, the metrics connection, where alert rules live, the user-symptom queries, the SLO targets and the incident tool. Load with alert-noise-runbook. Edit a value, then publish Alert noise triage again.
---
# Alert noise triage values

These are the facts about this account that alert-noise-runbook leaves out. When a value is missing or marked "none", the check that needs it answers "unknown" and names the value.

Installed from: production-ops-templates, prometheus-alert-noise-triage. Upgrades replace the method skill, never this one.

## Alert posts

- Channel: #alerts
- Posted by: Alertmanager (Slack receiver) and Grafana Alerting
- A resolved post: its title starts with [RESOLVED], RESOLVED or [OK], or its status is resolved
- Other bots in this channel whose posts are not alerts: the deploy bot, CI notices

## Production

- Metrics tool: grafana_query_metrics, connection "Grafana production"
- Cluster label key in ALERTS: cluster
- Production value: prod-us
- Production namespace (for user-symptom checks): shop
- Staging markers: a cluster label other than prod-us, env=staging, environment=staging, env=dev
- Never read these (staging or other environments): "Grafana staging"

## Where alert rules live (first hit wins)

1. Repository https://github.com/acme/gitops, branch main, path monitoring/prod-us, search "alert: <alertname>" (PrometheusRule YAML)
2. Repository https://github.com/acme/terraform, branch main, search "<alertname>" (Terraform)
3. Repository https://github.com/acme/gitops, path monitoring/prod-us, search "title: <alertname>" (Grafana provisioning)

## User-symptom queries

Replace SVC with the service. Windows are 30 minutes.
- Error share in percent: 100 * sum(rate(http_server_request_duration_seconds_count{cluster="prod-us", service="SVC", http_response_status_code=~"5.."}[30m])) / sum(rate(http_server_request_duration_seconds_count{cluster="prod-us", service="SVC"}[30m]))
- p95 latency in seconds: histogram_quantile(0.95, sum by (le) (rate(http_server_request_duration_seconds_bucket{cluster="prod-us", service="SVC"}[30m])))

## SLO targets

- Per service, used for the burn-rate suggestion: none. Write one line per service, for example "checkout: 99.9 % of requests answered without 5xx, 30 days". With none, the agent suggests 99.9 % and asks for the real target.

## Incidents

- Incident tool: none. To check for an open incident, add your issue tracker's list tool to agent.md and name it here with how to search (for example: issues titled "SEV<n> <service>: ..." in team Platform).

## Alertmanager

- repeat_interval on non-paging routes: 4h (the default)
- Paging severities: critical, page
