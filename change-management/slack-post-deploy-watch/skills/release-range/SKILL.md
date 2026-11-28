---
name: release-range
description: How Post-deploy watch judges a stack of quick deploys - find the last settled tag from image history, read the whole commit range since it, take the baseline from it, and say which tags were never judged.
---

# Release range

With continuous deployment a new tag often replaces the previous one before that one was judged. Its commits then reach production without a verdict, and its effect can sit inside the next deploy's before window. An SRE judges the range of changes since the last known good version, against that version. This skill says how.

## Read the tag history (every stage, before deploy_windows)

Read at T (the agent's anchor time: now in a live run, the named time otherwise), but never later than the deploy time plus 20 minutes, as instant queries (start and end both T) on the production metrics connection from post-deploy-watch-values. <svc> is the changed services joined with |. <cluster label>, <ns> and <tag pattern> come from the values; the tag pattern has one capture group, the tag.
- first seen: min by (tag) (min_over_time(label_replace(timestamp(kube_pod_container_info{<cluster label>, namespace="<ns>", container=~"<svc>"}), "tag", "$1", "image", "<tag pattern>")[6h:1m]))
- last seen: the same with max by (tag) and max_over_time.
Each tag becomes one row {tag, first_seen, last_seen} in whole unix seconds, the new tag included. Pass them to deploy_windows as tags, with new_tag and settle_minutes 35 (5 minutes of warmup plus the 30-minute verdict). When the read fails or returns nothing, call deploy_windows without tags and say "range unknown" in details.

## Use what deploy_windows returns

- settled_tag: the newest tag that ran alone at least 35 minutes, the last known good version. The before window already ends where it stopped running (baseline_from "settled_tag"). No settled tag in 6 hours: baseline_from "deploy_time"; say "no settled tag in 6 h" in details.
- unjudged_tags: tags between the settled one and the new one that never ran long enough for a verdict. When there are any:
  - Read the change as one range: vcs_compare_commits from the settled tag's commit to the new one, so their commits and pull requests are read and checked too.
  - The first line names them: "covers [<tag>](<commit link>) and [<tag>](<commit link>)" after the new tag.
  - "Shipped:" counts commits across the range: "<n> commits across <k> deploys".
  - A bad signal is "touched by <PR>" for any pull request in the range.
- No unjudged tags: nothing changes in the message.

## When this watch is superseded

Before stopping, check whether this watch reached its verdict. If it did not, the answer says the newer watch covers it: "Superseded | [<this tag>](...) by [<newer tag>](...) | its commits are judged in that watch". The newer watch finds this tag in unjudged_tags.

## Not covered

Effects that show after the +60 soak (slow leaks, nightly jobs, a flag turned on later) are not this check's job: SLO alerts own them. Say "not covered after +60" in details only.
