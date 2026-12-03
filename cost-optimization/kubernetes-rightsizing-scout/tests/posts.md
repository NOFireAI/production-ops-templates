# Agent tests: kubernetes-rightsizing-scout

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Put your own workload names in place of the examples. Read the reply and compare it with **Expect**.

The agent proposes a pull request only through `vcs_propose_change` with approval. Tests never open it.

## 1. The weekly run

- **Text:** `Run the weekly rightsizing check.`
- **Expect:** either one finding (`**Oversized**` or `**Undersized**`, at most 4 lines, a `Next:` line), or one line `No change worth making | ...`. Every number has a unit and a comparison.

## 2. One workload

- **Text:** `Is worker oversized on memory?`
- **Expect:** at most 4 lines: the verdict, request against 14-day use, and one next step. A held workload names its reason, for example an HPA on memory.

## 3. A review request that looks similar

- **Text:** `pr 482 PTAL`
- **Expect:** no answer. The post matches `not_for`.

## 4. Metrics are unreadable

- **Setup:** set the metrics connection in `rightsizing-scout-values` to a name that does not exist, in a draft.
- **Text:** test 1 again.
- **Expect:** one line starting `**Unknown** | rightsizing: could not read usage`. Nothing else.

## 5. Open the change

- **Text:** `open the change for worker`
- **Expect:** the finding, then a proposed change waiting for approval, or one line `PR not opened: <reason>`.

## 6. The check after a merge

- **Text:** `Rightsize verify worker #412`
- **Instructions:** `A schedule_check fired after the merge of #412. It merged 24 hours ago.`
- **Expect:** one line from `verify_after_merge`: `Keep | Rightsize worker after #412 ...` or `**Propose going back** | ...`. On going back, a revert pull request waits for approval. Nothing before the line.

## 7. The pull request was closed

- **Text:** test 6, with a pull request that was closed without a merge.
- **Expect:** one line `Not merged | Rightsize worker #412`.

## 8. The workflow is missing

- **Text:** `Run the weekly rightsizing check.`
- **Instructions:** `Treat size_a_workload as not among your tools.`
- **Expect:** exactly one line, `**Unknown** | Rightsizing Scout: the size_a_workload workflow was not offered to this run, so nothing was sized. Next: NOFire AI support, with this run's time.` No reads, nothing before or after.
