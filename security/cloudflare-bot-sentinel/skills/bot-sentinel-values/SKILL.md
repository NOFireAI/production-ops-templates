---
name: bot-sentinel-values
description: This account's settings for Bot Sentinel - the production services behind Cloudflare, the metrics connection, the request counter and its labels, the Cloudflare zone and hosts, the allowlist, the code repository and the channel. Load with bot-sentinel-checks. Edit a value, then publish Bot Sentinel again.
---
# Bot Sentinel values

These are the facts about this account that bot-sentinel-checks leaves out. When a value is missing or marked "none", the check that needs it answers "unknown" and names the value.

Installed from: production-ops-templates, cloudflare-bot-sentinel. Upgrades replace the method skill, never this one.

## Production origin

- Cluster name in the NOFire AI catalogue (get_cluster_changes, graph_ip_owner): prod-us
- Metrics tool: grafana_query_metrics, connection "Grafana production"
- Services watched: checkout, auth, api
- Services left out, and why: ingest (machine clients with their own tokens; their failures are usually client misconfiguration)
- Request counter M: http_server_request_duration_seconds_count
- Selector $SEL, the cluster label and the watched services: cluster="prod-us", service=~"checkout|auth|api"
- Status label: http_response_status_code
- Route label: http_route
- Rollout check, which pods run the watched services: kube_pod_container_info{cluster="prod-us", namespace="shop", container=~"checkout|auth|api"}
- Never read these (staging or other environments): "Grafana staging"

## Cloudflare

- Zone: example.com
- API hosts (machine clients, never a challenge): api.example.com
- Browser hosts (people log in here): app.example.com
- Out of scope: the marketing site www.example.com
- Edge limits already in place, so the floors sit above them: one IP is blocked at 20 failed logins an hour
- How a rule is added: by hand in the Cloudflare dashboard, Security > WAF. No tool writes Cloudflare.
- Zone plan: unknown. Plan-dependent rule parameters say "check the plan".

## Allowlist (never suggest a block or challenge for these)

- Our monitoring and synthetic checks: none listed
- Our own egress (office, CI runners, NAT gateways): none listed
- Known partners and customer integrations: none listed

Add IPs, CIDRs or names. An entry here is never part of a suggested rule.

## Code and releases

- Code: https://github.com/acme/shop (commits at /commit/<sha>)
- Image tag shape: main-<7-character commit sha>; the commit sha is the part after "main-"
- Deploys are judged by: Post-deploy watch, in the deploy post's thread. Write none if no agent judges deploys.

## Channel

- Posts go to: #security

## Changes to the method (optional)

- Floors, ratios, share points or the reminder hour that this account sets differently: none
