---
name: finops-weekly-values
description: This account's settings for FinOps weekly - the scheduled run message, the AWS cost connection, the monthly budget, the request count query, the cost allocation tag, the repositories and cluster to search for causes, owners by service, and planned spend. Load with finops-weekly-checks. Edit a value, then publish FinOps weekly again.
---
# FinOps weekly values

These are the facts about this account that finops-weekly-checks leaves out. When a value is missing or marked "none", the step that needs it is skipped and named as Not read; the cost reads themselves never depend on it.

Installed from: production-ops-templates, aws-finops-weekly. Upgrades replace the method skill, never this one.

## Runs

- Channel the weekly post goes to: #costs
- Scheduled run message, exactly: FinOps weekly scheduled run
- Other bots in that channel whose posts are not for this agent: AWS Budgets and Cost Anomaly Detection notifications (AWS Chatbot)

## AWS

- Cost tools: cost_explorer_get_cost, cost_explorer_forecast, cost_explorer_anomalies, connection "AWS billing"
- CloudTrail: cloudtrail_lookup_events, connection "AWS billing"
- Scope: the AWS account or organization that connection reads. Cost Explorer has no filter here, so the agent judges the whole account.

## Budget, requests and tags

- Monthly budget in dollars: none. With a number, the month forecast is judged against it every week.
- Request count query (cost per 1,000 requests): grafana_query_metrics on connection "Grafana production": sum(increase(http_server_request_duration_seconds_count{cluster="prod-us"}[7d])). Write none to skip.
- Cost allocation tag key: team. It must be activated in AWS Billing. Write none to skip.

## Where causes are found

- Infrastructure repositories (new or resized resources): https://github.com/acme/infrastructure, https://github.com/acme/gitops
- Rightsizing pull requests: https://github.com/acme/gitops, titles starting "Rightsize ". Write none when you do not run Rightsizing Scout.
- Cluster name in the NOFire AI catalogue, for node group and workload changes: prod-us. Write none to skip.

## Owners for the Next line

By Cost Explorer SERVICE name, a team, never a person:
- Amazon Elastic Compute Cloud - Compute: platform team
- EC2 - Other: platform team
- Amazon Relational Database Service: data team
- Amazon Bedrock: AI team
- Credits, refunds and discounts (the credits owner): Finance
- Any other service (the default owner): platform team

## Planned spend

A person adds a line when a rise is expected, and removes it after its dates. Format:
planned | service <Cost Explorer SERVICE> | from YYYY-MM-DD | to YYYY-MM-DD | usd_per_week <n> | owner <team> | why <text>

- none yet

## Changes to the method (optional)

Settings from finops-weekly-checks that this account sets differently, as policy names and values (for example "rise_min_usd 250"): none
