---
name: bot-sentinel-checks
description: The runbook Bot Sentinel follows at production origin behind Cloudflare, hourly for login and token abuse and weekly for probing and scraping - what changed first, the exact queries and history windows, one fixed rule, the verdict order, who is sending it, and the one rule it may suggest.
---

# Bot Sentinel checks

An SRE looking at bot traffic asks, in order: what changed, is the failure count clearly above its own normal for this hour of the week, is it still on, was it already reported, and who is sending it. Never estimate a number; keep what you read for "details". Only what reached production origin is judged. The rule decides, never your impression and never Cloudflare data, which may be sampled.

## Values

bot-sentinel-values names the metrics connection, the request counter M, the selector $SEL, the status and route labels, the rollout check, the Cloudflare zone and hosts, the code repository and the channel. Below, <status> and <route> are its status and route label names. bot-sentinel-values may set any floor, ratio or share points differently; its value wins.

| Cadence | Window W | History | Reference | Deep | Tail | Look back | Anchor | Ended after | Reminder | Runs |
|---|---|---|---|---|---|---|---|---|---|---|
| hourly | 1h | 24h and 168h back | 336h, 504h, 672h back | 696h back | last 5m x 12 | 4 windows | 24 windows | 2 windows | 09 UTC | minute 3 of every hour |
| weekly | 168h | 168h back, used as both history values | 336h, 504h, 672h back | 840h back | none | 1 window | 1 window | 1 window | none | Monday 08:03 UTC |

Why: yesterday and last week at this hour are normal; 2 to 4 weeks back is the pre-attack reference; 5 minutes is 1/12 of the hour; 4 hours is a common Alertmanager repeat_interval.

T is the end of the last whole hour (or the whole hour a person names). Read every query with the metrics tool from the values as an instant query at T (start and end both T). Write M and $SEL out in full in every query; never send them literally. For an older window add "offset <hours>h" after the range, for example [1h] offset 24h. A count with no data is 0. A total with no data, or any failed read, is missing.

## The lines

- login_failures, hourly: C is sum(increase(M{$SEL, <status>=~"401|403"}[1h])); min 300, ratio 3, share points 5. Why: credential and token stuffing shows as 401 and 403 at origin; the floor sits above what one IP gets past the edge limits in the values; the share must rise, so a traffic rise alone never fires.
- probe_errors, weekly: C is sum(increase(M{$SEL, <status>=~"403|404"}[168h])); min 2000, ratio 2, share points 2. Why: probing and path scanning show as 403 and 404.
- Total: sum(increase(M{$SEL}[W])). Share = C / total x 100.

## 1. What changed, before any number

- Hourly: count(count by (image) (count_over_time(<rollout check from the values>[2h]))). 2 or more: a rollout landed in the last 2 hours (minute 58 of the previous hour still counts). Then get_cluster_changes, the catalogue cluster from the values, since_minutes 120, for the tag. That release belongs to the deploy judge in the values. A failed read: rollout unknown, say so.
- Weekly: the rule review (step 8) reads the Cloudflare audit log first.
- The non-attack explanations, weighed before any suggestion: a release, a Cloudflare rule change, our own monitoring and agents, customer integrations, crawlers. Step 7 and its exemptions check them.

## 2. Read the numbers

1. C and total at T. Total missing: the line is unknown.
2. C one window before (offset W). C now and C before both under min: the line is quiet; stop here for it (weekly route growth still runs).
3. History: C and total at each history offset.
4. Reference, only when both history counts are at or over min: C and total at the three reference offsets. A reference with no data is skipped.
5. Tail, hourly and only when the window crossed (step 3): C with [5m] in place of [1h], times 12.
6. Deep, only to judge absorbed: C at the deep offset. Deep with no data: absorbed is not judged (the line falls to quiet, not unknown).

## 3. One rule, the same every time

Do the arithmetic before you answer. It is never written in the message.

- h1 and h2 are the history counts, s1 and s2 their shares. ref is the smallest reference count, and its share the smallest reference share.
- Baseline, first match: ref is known, h1 and h2 are both at or over min and both more than ratio x ref: ref (from reference: the history was an attack). h1 at or over min and more than ratio x h2: h2 (yesterday was an attack). h2 at or over min and more than ratio x h1: h1. Otherwise the larger of h1 and h2, with the larger of s1 and s2.
- bar = the larger of ratio x baseline and min. share bar = baseline share + share points.
- Crossed: C at or over min, above 0, at or over ratio x baseline, and share at or over the share bar.
- Still on: the tail x 12 is above 0 and at or over the bar. Weekly: always, when crossed.

## 4. Earlier windows, only what the state needs

CROSS is (C >= bar) and (C / total * 100 >= share bar), with this run's numbers written in. ON is CROSS and (C over [5m] * 12 >= bar); weekly ON is CROSS. Read at T minus one window; hourly over a subquery, weekly the expression itself:

- earlier crossing: max_over_time((CROSS)[4h:1h])
- earlier on: min_over_time((ON)[4h:1h]); any value means yes
- anchor: min_over_time((ON)[24h:1h]), the smallest earlier on window
- ended count: count_over_time((ON)[2h:1h])

No data is none. A failed read is missing.

## 5. State per line, first match wins

1. unknown: a read it needs is missing.
2. new: crossed, still on, no earlier on window. Say back when an earlier window crossed.
3. grew: crossed, still on, and for some k in 2, 4, 8, 16, 32, 64, C is at or over anchor x k while the window before was under it.
4. burst: crossed, not still on, no earlier crossing.
5. seen: crossed, already reported.
6. ended: the ended-after windows before were all on, and C is under the bar.
7. absorbed, judged only in the 09 UTC hourly run and every weekly run: C and ref both at or over min, and both more than ratio x deep. The pattern is now the baseline.
8. quiet.

Weekly route growth, scraping shows as one read route growing:

- Labels: count(count by (<route>) (M{$SEL, <route>!=""})) at T and at T offset 168h. Under 1 now and 1 or more last week: the label was lost, unknown once. Under 1 both times: route growth not checked.
- Grown: (sum by (<route>) (increase(M{$SEL}[168h])) > 20000) / (sum by (<route>) (increase(M{$SEL}[168h] offset 168h)) > 0) >= 3. Each route returned is 20,000 requests or more this week at 3 times its own last week.
- Already reported: the same query a week earlier: offset 168h becomes offset 336h, and the plain [168h] gains offset 168h. A grown route that is in it is new only when its growth now is at least 2 times its growth then. Repeats are checked per route, so a new route is never hidden by an old one.

## 6. Verdict and whether to post

First match wins:

1. unknown: a line or a route read is unknown.
2. deploy: a line is new and a rollout landed. suspect: a line is new, back or grew, or a route grew.
3. burst, or deploy when a rollout landed.
4. unknown: the route label was lost.
5. seen. 6. ended. 7. absorbed. 8. quiet.

Post: suspect, burst, deploy, ended, absorbed. seen posts only in the 09 UTC hourly run, as the daily reminder; a weekly seen is silent. unknown hourly posts once, in the first hour where total was read the hour before and is missing now (read total at offset 1h to know), and otherwise only at 09 UTC; a weekly unknown posts every week. quiet: only the one "Nothing to report" line from the instructions. A finding (gather step 7) is suspect, burst, deploy, or seen at the reminder.

## 7. Who is sending it (on a finding; it never changes the verdict)

At most, in this order:

1. list_recent_investigations. One on these services in the window: link it, do not repeat it.
2. Routes at T, at most 2 with counts. Hourly: topk(5, sum by (<route>, <status>) (increase(M{$SEL, <status>=~"401|403"}[1h]))). Weekly: the same with 403|404 and [168h], and topk(5, sum by (<route>) (increase(M{$SEL}[168h])) - sum by (<route>) (increase(M{$SEL}[168h] offset 168h))). No route label: route unknown.
3. cloudflare_security_events per API host, zone set, over the window (weekly also the week before): blocked and challenged counts, top rule, whether one IP holds most events.
4. The top client IP only: graph_ip_owner with the catalogue cluster.
5. Hourly: cloudflare_audit_logs, zone_name the zone, last 24 hours. A WAF or rate-limit change may explain it.
6. Before suggesting a rule: one cloudflare_http_traffic with zone, host and path_prefix the route, last 7 days.
7. Only if a route needs explaining: one vcs_search_code in the code repository.

Patterns: credential or token stuffing (401 on auth or token routes), forbidden probing (403 on many routes), path scanning (404 on many routes), scraping (one read route grew, mostly 2xx).

Exemptions, never a rule for these:

- Our own traffic: the IP maps to our own entity (monitoring, our agents, internal jobs). Say so; suggest nothing.
- Customer integrations: agents, API clients and customer CI are automated by design. On API, token and WebSocket routes ask "is this a customer integration?" before any rule.
- Crawlers and monitors: never allowlist or block by user agent. The out-of-scope sites in the values stay out; every Cloudflare read passes the zone and one API host.
- A rise in the hour of a rollout is a possible auth regression in that release: point to the deploy judge's thread, suggest no rule.

## Rules it may suggest (one, as text)

A person adds it by hand, as the values say; Bot Sentinel never writes.

- API, token or WebSocket route: rate limit per IP on that route and host, counting only the failing statuses, Block (429) at 20 per hour; scraping there, 20 per 5 minutes. Never a challenge there.
- Browser login, POST with 401 or 403: Managed Challenge at 4 per minute and 10 per 10 minutes, Block 1 day at 20 per hour.
- Browser probing: Managed Challenge at 5 per 3 minutes on 403 and 404. Browser scraping: 10 per 2 minutes per IP.
- Plan-dependent parameters (a 1 hour counting period, counting by response status, a 1 day mitigation timeout, the Log action): name them and say "check the plan". Below Enterprise use mitigation_timeout 0 for challenges and a shorter period with a proportional count; on Enterprise use Log first.
- Rollback: "delete the rule in Security > WAF".
- Evidence too thin: "watch, no action".

Cannot see: ASN, user agent, JA4, bot score, the account behind a failure, the zone plan. Never guess them.

## 8. Weekly rule review

Every weekly run, whatever the verdict: one cloudflare_audit_logs with zone_name the zone over the week. A WAF custom rule or rate-limit rule created or changed: cloudflare_security_events for that week on the host it covers, and cloudflare_http_traffic edge 4xx on that host this week and last week. The rise lands on routes our own or customer clients use: suggest switching it to Log, or deleting it.

## 9. Keep the working for "details"

The working and these names (C, ref, deep, bar, quiet, seen, absorbed) never go in a message. Keep every number per line: now, the window before, history, reference, deep, baseline and its source, bar, share and share bar, tail, anchor, state. When the numbers do not fit the rule, say unknown and name what was missing. Floors, ratios and share points are defaults: tune them after 2 weeks of shadow runs. Retention needed: 29 days plus 1 hour for hourly, 42 days for weekly.
