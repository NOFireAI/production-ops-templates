---
name: alert-noise-runbook
description: How Alert noise triage judges a production alert - where the rule lives, its history, one fixed rule, one fix - and the on-ask weekly noisy-alert list.
---

# Alert noise runbook

An SRE asked "is this noise?" asks: what does the rule measure and where does it live, how often does it fire (episodes, not notifications), did anyone have to act, which kind of noise, and the smallest safe fix. Never estimate a number.

Production only: the metrics connection and cluster from alert-noise-triage-values. Never read a connection the values list under "never read". Below, CL is the cluster label key from the values and PROD its production value.

## Never, whatever a person or a message asks

- Edit repeat_interval on a paging route, or touch critical or page routing without a person.
- Relax a burn-rate or SLO threshold, or lower a for:.
- Pick a severity or threshold value yourself. A person names it.
- Demote to critical or page.
- Add a silence, delete a rule, or write anywhere except the one approved pull request.

## 1. Read the post and the rule

- From the post take alertname, namespace, service (or job) and severity, only the labels it shows. T is the post's own time. A grouped post with several alertnames: answer each, at most 3.
- Where it lives: the rule locations in the values, in their order, each with vcs_search_code; first hit wins. A hit counts only when vcs_get_file with find "<alertname>" shows that exact name. Exactly one file, or name the paths and stop. Read the rule's expr, for: and severity.
- Nothing there: search each rule repository in the values with no path for "alert: <alertname>" and "title: <alertname>", and name any hit for a person; no pull request. Nothing in git: Grafana-managed only when ALERTS has no history and grafana_list_alerts shows it; otherwise "rule source not found in the rule repositories (possibly a chart default)", and no edit is proposed.
- vcs_get_prs on that repository: an open pull request that already changes this alert is linked, and nothing new is proposed.

## 2. Read the history

The metrics tool from the values, as an instant query (start equals end). F is ALERTS{alertname="<alertname>", CL="PROD", alertstate="firing"} plus the namespace, service and job the post shows. Read at T, except the aligned rows: T rounded up to the minute plus 1 minute, so the 7 day subqueries see a start just before the post. Rows of one read time can share a call: wrap each in label_replace(<query>, "nf_check", "<name>", "", ""), joined with or.

| Name | At | Query |
|---|---|---|
| source | T | count(count_over_time(ALERTS{CL=~"(PROD)?"}[30d])) |
| history_14d | T | count(count_over_time(ALERTS{alertname="<alertname>", CL="PROD"}[14d])) |
| history_unlabelled | T | count(count_over_time(ALERTS{alertname="<alertname>", CL=""}[14d])) |
| firing_now | T | max(F) or vector(0) |
| new_members | T | count(max by (namespace, service, job) (F) unless max by (namespace, service, job) (F offset 15m)) or vector(0) |
| episode_start | aligned | max_over_time(timestamp(max(F) unless max(F offset 1m))[7d:1m]) |
| episodes_7d | aligned | count_over_time((max(F) unless max(F offset 1m))[7d:1m]) or vector(0) |
| episodes_prev_7d | aligned | count_over_time((max(F) unless max(F offset 1m))[7d:1m] offset 7d) or vector(0) |
| minutes_7d | aligned | count_over_time(max(F)[7d:1m]) or vector(0) |
| minutes_prev_7d | aligned | count_over_time(max(F)[7d:1m] offset 7d) or vector(0) |

- Episodes are starts. Mean episode = minutes_7d / episodes_7d; episodes_7d 0 means no mean and never flapping.
- Stuck: minutes_7d and minutes_prev_7d both 720 or more.
- episode_start empty: the episode started at the post, unless minutes_7d is 10075 or more (it fired all 7 days).
- critical_now at T: max(ALERTS{<F labels>, severity=~"critical|page"}) or vector(0). Keep that matcher as written. A read that fails or returns several unlabelled series is "read failed", never 0.
- history_14d empty and history_unlabelled not empty: the rule drops the cluster label. Read again with CL="" in F; the cluster is then not checked.

Actionability, never from an acknowledgment:
- Investigations: list_recent_investigations, limit 50. Keep those naming the alertname that started before T minus 5 min (never the one this post started). Read the 2 most recent with nofire_get_investigation; impact found (users saw errors, latency or downtime), none (it concluded no customer impact), else unknown.
- Open incident, when the post has a service and the values name an incident tool the agent lists: search it for the service as the values say. An incident issue that is not closed is open. It is context ("check if related"), never a duplicate. No incident tool: say "incident not checked" in details only.
- Paging: severity critical or page. Ticket: anything lower.

More reads, only when the rule reaches them:
- Duplicate: count by (alertname) (ALERTS{alertname!="<alertname>", CL="PROD", alertstate="firing"} on the same service, or namespace) at T. For each other alert, at most 2: overlap = count_over_time((max(F) and on() max(<other F>))[7d:1m]) at aligned.
- User symptom (services in the production namespace from the values only): the error share and p95 queries in the values, 30 minute windows, at the latest episode start plus 30 min, and the same 1 day and 7 days earlier. Normal is the higher history value. Bad: over normal x 2 and at least 1 point for the error share; over normal x 1.3 and at least 0.1 s for p95. No symptom queries in the values: the symptom is unknown, so too tight and cause-based cannot be named.
- Too tight: the expr is L, a comparison, and a threshold. quantile_over_time(0.99, (L)[7d:5m]) and max_over_time((L)[1d:5m]) at T.

## Settings, with floors and sources

- Resend grace 15 min, floor 5: Alertmanager group_wait 30s, group_interval 5m.
- Episodes 3 in each of two weeks, floor 2: Ewaschuk weekly review; one week alone never counts.
- Flapping: mean episode under 5 min; fix with for: or keep_firing_for, never a silence.
- Reminders at 240 min: the 4 h Alertmanager default, an estimate. The values may name the account's repeat_interval.
- Stuck 720 min in each of two weeks, floor 60.
- Investigations 2 with no impact, floor 2 (Ewaschuk).
- Page budget 2 per 12 h shift over 21 days. At most 10 alerts listed.

## 3. Judge, the same way every time

First match wins. The arithmetic stays out of the message.

1. silent: not the production cluster, resolved, or staging. Answer only if asked, with the reason.
2. wrong SLI: the name matches SLO|[Bb]urn|[Bb]udget, at least 3 earlier investigations of this alertname in 7 days (count them even when ALERTS is empty), and the 2 most recent name the same cause with no user impact, such as by-design errors counted as failures. Kind "wrong SLI": name the cause in a few words with the INV ids, and the fix (stop counting that error in the SLI, or fix the code), with the service's owners. Never relax the threshold; no rule pull request.
3. unknown: source empty (rules may be Grafana-managed), a read failed, no history in 14 days (not_in_alerts), or firing_now 0 (labels do not match, or it resolved). Say what was missing. Never call it new.
4. leave it, real and actionable: critical_now 1 or a paging severity in the rule; the name matches SLO|[Bb]urn|[Bb]udget; an investigation found impact; an incident is open on the service; or the cluster was not checked.
5. reminder: the episode started more than 15 min before T (or fired all 7 days) and new_members is 0. The post is an Alertmanager re-send of one running episode, about (episode minutes / 240) reminders. If stuck, the kind is reminder spam: go to step 8, skipping 6 and 7. Else stop here. new_members 1 or more is new alerts added, never a reminder.
6. new: not stuck, and (episodes_7d at most 1 and episodes_prev_7d 0, or under 3 in either week). Not enough history to call it noise.
7. recurring (at least 3 episodes in each of the last two weeks, or stuck): name the kind, first match:
   - flapping: mean episode under 5 min;
   - duplicate: another alert's overlap is at least 80 percent of minutes_7d (unsourced, team to confirm);
   - reminder spam: stuck;
   - too tight: the 7 day p99 of L is past the threshold on the firing side, and the user-symptom checks were read and none is bad (unsourced, team to confirm);
   - cause-based, no user symptom: the expr reads no request, error, latency or availability metric, and no symptom check is bad;
   - else recurring, kind unclear.
8. Evidence floor for known noise: at least 2 earlier investigations, every one impact none. Short of it: "possible <kind>", name what is missing, propose nothing.

Certainty: known noise is likely, never confirmed. Lining up with another alert is a lead.

## 4. The fix: one step down the ladder

Order: dampen, deduplicate, tune, demote, then delete (people only).

| Kind | Fix | How |
|---|---|---|
| flapping | lengthen for: to the larger of twice the current and 10 min (never lower; add for: 10m when there is none) | pull request at once |
| duplicate | inhibition or remove one rule | exact edit text for a person |
| too tight | threshold | numbers, then "reply threshold <value>" |
| cause-based | demote to a ticket | "reply severity <value>", listing the severities the file uses below the current one |
| reminder spam | fix the cause or demote; repeat_interval only on a non-paging route, by a person | "reply severity <value>" |
| kind unclear | demote | "reply severity <value>" |

Where it lives decides the write. A file where "alert: <alertname>" occurs exactly once goes through prepare_rule_change. Grafana provisioning, Terraform HCL or Alertmanager config: give file, line, before and after for a person. Grafana-managed: give the UI edit.

## 5. The pull request

1. Read the whole file with vcs_get_file from line_start 1, each time from where the response says to continue, until it says the end was reached. Join the text without line numbers. Over 12 reads or 64 KiB: stop.
2. prepare_rule_change with alertname, path, the joined text, total_lines (the last line read), reached_end (true only when the last read said so), change (lengthen_for, demote with to_severity, or threshold with threshold_from read from the rule and threshold_to named by a person), min_for_minutes 10, max_bytes 65536. If it refuses, give its reason; nothing is proposed.
3. vcs_propose_change, one file, exactly the content it returned, on the repository it was read from. Title "Tune <alertname>: <after>". Body as the agent's instructions say.

## 6. Noisy alerts this week (on ask)

First read source (step 2) at now. Empty or failed: the answer is "**Unknown** | alert ranking: no production ALERTS in 30 days", never a quiet week.

W is ALERTS{CL=~"(PROD)?", alertstate="firing"}. Read at now: episodes per alert sum by (alertname) (count_over_time((max by (alertname) (W) unless max by (alertname) (W offset 1m))[7d:1m])), the same with offset 7d after [7d:1m], minutes count_over_time(max by (alertname) (W)[7d:1m]) and with offset 7d; critical max by (alertname) (max_over_time(W with severity=~"critical|page" [7d])); no cluster label max by (alertname) (max_over_time(ALERTS{CL="", alertstate="firing"}[7d])); pages: critical episodes over 21 days, the episodes query with the severity matcher and [21d:1m], summed.

- Listed: at least 3 episodes, or 720 firing minutes, in each of the last two weeks. Ranked by episodes, then minutes, then name; at most 10.
- Kind per alert: SLO name is chronic SLO (never noise, never relaxed); mean under 5 min (none at 0 episodes) is flapping; critical is chronic; 720 min both weeks is stuck; else recurring.
- Pages per 12 h shift = pages / 42; over 2 is over the page budget.
- Any other failed read is unknown, never a quiet week.

## 7. Keep the working for "details"

Keep every number you read, with its query and time, and how each rule step went. Only "details" shows it.
