---
name: post-deploy-watch-values
description: This account's settings for Post-deploy watch - which Slack post announces a production deploy, the production cluster and namespace, the metrics and logs connections, the label names, the tag format, the repositories, the escalation channel and the rollback check. Load with post-deploy-checks. Edit a value, then publish Post-deploy watch again.
---
# Post-deploy watch values

These are the facts about this account that the method skills leave out. post-deploy-checks and release-range read every value here. When a value is missing or marked "none", the check that needs it answers "unknown" and names the value.

Installed from: production-ops-templates, slack-post-deploy-watch. Upgrades replace the method skills, never this one.

## Deploy posts

- Channel: #deploys
- Posted by: the Argo CD Notifications bot
- A production deploy post: says the application shop was deployed to production. Every other deploy post (other applications, other environments, build notices, sync messages) is not for this agent.
- Example production post: ":rocket: shop deployed to production. Image ghcr.io/acme/shop:main-1a2b3c4 (was main-9f8e7d6). Change: 4d5e6f7"
- From the post take: the new tag, the previous tag when the post lists one, and the gitops commit when the post has one.

## Production

- Cluster name in the NOFire AI catalogue (list_entities, get_cluster_changes, get_entity_dependencies): prod-us
- Metrics tool: grafana_query_metrics, connection "Grafana production"
- Cluster label in PromQL: cluster="prod-us"
- Namespace: shop
- Logs tool: log_message_counts, connection "Grafana production"
- Log stream selector: {cluster="prod-us", namespace="shop"}, add container="<service>" for one service
- Log message field: messages are JSON; add | json and count by msg
- Never read these (staging or other environments): "Grafana staging"

## Image and tags

- Image: ghcr.io/acme/shop
- Tag shape: main-<7-character commit sha>, for example main-1a2b3c4
- Tag pattern, to pull the tag out of an image name in PromQL: .*:(main-[0-9a-f]{7}).*
- Commit sha from a tag: the part after "main-"
- Suffixes to ignore when comparing tags: none

## Repositories

- Code: https://github.com/acme/shop (commits at /commit/<sha>, pull requests at /pull/<n>)
- Gitops: https://github.com/acme/gitops, branch main
- Where the production tag is set: apps/shop/overlays/production/kustomization.yaml, field newTag. A rollback sets it back to the previous tag.
- Application name for rollback titles: shop

## People and channels

- Escalation channel: #incidents. Only for a broken service, a confirmed regression or a rollback that did not recover. Write none to never escalate.
- Rollback check: 45 minutes after the rollback pull request merges (the deploy sync plus a 30-minute window; at most 1440).
- Root cause: hand off to nofire/rci, the built-in NOFire AI investigator.

## Changes to the method (optional)

- Thresholds or timeline values from post-deploy-checks that this account sets differently: none
- Team KPIs, one per line, in the form post-deploy-checks gives: none
