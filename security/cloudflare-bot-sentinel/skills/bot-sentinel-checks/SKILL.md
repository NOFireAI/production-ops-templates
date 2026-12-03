---
name: bot-sentinel-checks
description: The runbook Bot Sentinel follows at production origin behind Cloudflare, hourly for login and token abuse and weekly for probing and scraping - what changed first, the exact reads, the judge_bot_counts workflow that applies the one fixed rule, who is sending it, and the one route rule it may suggest.
---

# Bot Sentinel checks

An SRE looking at bot traffic asks, in order: what changed, is the failure count clearly above its own normal for this hour of the week, is it still on, was it already reported, and who is sending it. Never estimate a number; keep what you read for "details". Only what reached production origin is judged. The judge_bot_counts workflow applies the rule; never your impression and never Cloudflare data, which may be sampled.

## Values

bot-sentinel-values names the metrics connection, the request counter M, the selector $SEL, the status and route labels, the rollout check, the catalogue cluster, the Cloudflare zone and hosts, the allowlist, the code repository and the channel. Below, <status> and <route> are its status and route label names. A floor, ratio or share points it sets under "Changes to the method" replaces the default here.

| Cadence | Window W | History | Reference | Deep | Tail | Look back | Anchor | Ended after | Reminder | Runs |
|---|---|---|---|---|---|---|---|---|---|---|
| hourly | 1h | 24h and 168h back | 336h, 504h, 672h back | 696h back | last 5m | 4 windows | 24 windows | 2 windows | 09 UTC | minute 3 of every hour |
| weekly | 168h | 168h back, used as both history values | 336h, 504h, 672h back | 840h back | none | 1 window | 1 window | 1 window | none | Monday 08:03 UTC |

Why: yesterday and last week at this hour are normal; 2 to 4 weeks back is the pre-attack reference; 4 hours is a common Alertmanager repeat_interval.

T is the end of the last whole hour (or the whole hour a person names). Read every query with the metrics tool from the values as an instant query at T (start and end both T). Write M and $SEL out in full in every query; never send them literally. For an older window add "offset <hours>h" after the range, for example [1h] offset 24h.

## The lines

- login_failures, hourly: C is sum(increase(M{$SEL, <status>=~"401|403"}[1h])); min 300, ratio 3, share points 5. Why: credential and token stuffing shows as 401 and 403 at origin; the floor sits above what one IP gets past the edge limits in the values; the share must rise, so a traffic rise alone never fires.
- probe_errors, weekly: C is sum(increase(M{$SEL, <status>=~"403|404"}[168h])); min 2000, ratio 2, share points 2. Why: probing and path scanning show as 403 and 404.
- Total: sum(increase(M{$SEL}[W])).

## 1. What changed, before any number

- Hourly: count(count by (image) (count_over_time(<rollout check from the values>[2h]))). 2 or more: a rollout landed in the last 2 hours (rollout yes). Then get_cluster_changes, the catalogue cluster from the values, since_minutes 120, for the tag. That release belongs to the deploy judge in the values. A failed read: rollout unknown, say so.
- Weekly: the rule review (step 6) reads the Cloudflare audit log first.

## 2. Read every count, then call judge_bot_counts

Read all of these each run, per line; no shortcuts. A count with no data is 0. A total with no data, or any failed read, is left out (the workflow marks it missing).

- n: C at T. tn: total at T. p: C one window before (offset W).
- h1, th1 and h2, th2: C and total at the two history offsets.
- refs: C and total at the three reference offsets; pass only those that returned data, as {c, t}.
- deep: C at the deep offset; leave out when no data.
- tail, hourly: C with [5m] in place of [1h], not multiplied.
- Hourly also: total at T offset 1h; total_prev_ok is true when it had data.

Call judge_bot_counts with cadence, end_time T, rollout (hourly: yes, no or unknown), total_prev_ok (hourly), one line per check with its name, min, ratio, share_points and the counts, and, weekly, routes (step 4).

## 3. Earlier windows, when the workflow asks

When phase is "earlier", for each line in need_earlier write its threshold (bar) and share_threshold (sbar) into CROSS = (C >= bar) and (C / total * 100 >= sbar), and ON = CROSS and (C over [5m] * tail_mult >= bar) hourly, ON = CROSS weekly. Read at T minus one window; hourly over a subquery, weekly the expression itself:

- any: max_over_time((CROSS)[4h:1h]); on: min_over_time((ON)[4h:1h]); anchor: min_over_time((ON)[24h:1h]); ended: count_over_time((ON)[2h:1h]).

No data is 0. A failed read: leave that field out. Call judge_bot_counts again with the same inputs and earlier added to those lines. Never work out a state, a threshold or the verdict yourself: use what it returns.

## 4. Weekly route growth, scraping shows as one read route growing

- Labels: count(count by (<route>) (M{$SEL, <route>!=""})) at T and at T offset 168h: labels_now and labels_before.
- Grown: (sum by (<route>) (increase(M{$SEL}[168h])) > 20000) / (sum by (<route>) (increase(M{$SEL}[168h] offset 168h)) > 0) >= 3. Each route returned is 20,000 requests or more this week at 3 times its own last week: pass {route, growth}.
- Already reported: the same query a week earlier (offset 168h becomes offset 336h, the plain [168h] gains offset 168h). For a route in it, add growth_then. The workflow keeps a route as new only when growth is at least 2 times growth_then.
- A failed read: routes failed true.

## 5. Who is sending it (on a finding; it never changes the verdict)

A finding is verdict suspect, burst or deploy, or seen at the 09 UTC reminder. At most, in this order:

1. list_recent_investigations. One on these services in the window: link it, do not repeat it.
2. Routes at T, at most 2 with counts. Hourly: topk(5, sum by (<route>, <status>) (increase(M{$SEL, <status>=~"401|403"}[1h]))). Weekly: the same with 403|404 and [168h], and topk(5, sum by (<route>) (increase(M{$SEL}[168h])) - sum by (<route>) (increase(M{$SEL}[168h] offset 168h))). No route label: route unknown.
3. cloudflare_security_events per API host, zone set, over the window (weekly also the week before): blocked and challenged counts, top rule, whether one IP holds most events. Its client IPs are only for requests Cloudflare already acted on, never the IPs behind origin failures.
4. The top client IP only: graph_ip_owner, the catalogue cluster. On the allowlist, or our own entity: say so, suggest nothing.
5. Hourly: cloudflare_audit_logs, zone_name the zone, last 24 hours. A WAF or rate-limit change may explain it.
6. Before suggesting a rule: one cloudflare_http_traffic with zone, host and path_prefix the route, last 7 days.
7. Only if a route needs explaining: one vcs_search_code in the code repository from the values.

Patterns: credential or token stuffing (401 on auth or token routes), forbidden probing (403 on many routes), path scanning (404 on many routes), scraping (one read route grew, mostly 2xx).

Exemptions, never a rule for these: the allowlist; our own traffic (monitoring, our agents, internal jobs); customer integrations (machine clients, MCP clients, customer CI: on API, MCP, token and WebSocket routes ask "is this a customer integration?" before any rule); crawlers by user agent; the out-of-scope sites; a rise in the hour of a rollout (a possible auth regression in the deploy judge's release: point to its thread, suggest no rule).

## Rules it may suggest (one, as rule text)

Bot Sentinel never writes Cloudflare: a person adds the rule, as the values say. The suggestion is one rule, scoped to one host and one route, time-boxed, with how to undo it.

- Never a single-IP or IP-list block. Why, in one line when asked: IPs rotate in stuffing and scraping, and one shared egress IP (office, mobile carrier, customer NAT) carries many real users.
- API, MCP, token or WebSocket route: rate limit per IP on that route and host, counting only the failing statuses, Block (429) at 20 per hour; scraping there, 20 per 5 minutes. Never a challenge there: clients are not browsers.
- Browser login, POST with 401 or 403: Managed Challenge at 4 per minute and 10 per 10 minutes, Block 1 day at 20 per hour.
- Browser probing: Managed Challenge at 5 per 3 minutes on 403 and 404. Browser scraping: 10 per 2 minutes per IP.
- Time-box it: start in Log for 24 hours where the plan has Log, then switch to the action; review it after 24 hours with "check rule". Plan-dependent parameters (a 1 hour counting period, counting by response status, a 1 day mitigation timeout, the Log action): name them and say "check the plan".
- Rollback: "delete the rule in Security > WAF".
- Evidence too thin: "watch, no action".

Cannot see: ASN, user agent, JA4, bot score, the account behind a failure, the zone plan. Never guess them.

## 6. Weekly rule review

Every weekly run, whatever the verdict: one cloudflare_audit_logs with zone_name the zone over the week. A WAF custom rule or rate-limit rule created or changed: cloudflare_security_events for that week on the host it covers, and cloudflare_http_traffic edge 4xx on that host this week and last week. The rise lands on routes our own or customer clients use: suggest switching it to Log, or deleting it.

## 7. Keep the working for "details"

The working and these names (C, ref, deep, bar, quiet, seen, absorbed) never go in a message. Keep every number the workflow returns per line: now, the window before, baseline and its source, threshold, share and share threshold, tail rate, reference, deep, anchor, state. When a line is unknown, name what was missing. Floors, ratios and share points are defaults: tune them after 2 weeks of shadow runs. Retention needed: 29 days plus 1 hour for hourly, 42 days for weekly.
