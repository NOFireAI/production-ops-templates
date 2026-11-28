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
