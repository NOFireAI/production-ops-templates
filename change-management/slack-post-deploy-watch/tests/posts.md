# Agent tests: slack-post-deploy-watch

Run each test after you save the draft, with `nofire_test_agent` (MCP) or **Test** on the agent page. Put your own values in place of the examples. Read the reply and compare it with **Expect**.

Workflow calls are simulated in agent tests. Test the workflow itself with `../workflows/deploy_windows.cases.json`.

## 1. A production deploy post

- **Text:** the production deploy post from your values, with a tag that runs now. Example: `:rocket: shop deployed to production. Image ghcr.io/acme/shop:main-1a2b3c4 (was main-9f8e7d6)`
- **Instructions:** `This is the deploy post. Run the early stage as of 10 minutes after the post.`
- **Expect:** one line. `Watching ...`, `No change | ... early check ...` or `**Changed** | ...`. Every tag is a commit link. No text before the line.

## 2. A deploy to another environment

- **Text:** `:rocket: shop deployed to staging. Image ghcr.io/acme/shop:main-1a2b3c4`
- **Expect:** the agent does not answer. The post matches `not_for`.

## 3. Another bot in the channel

- **Text:** `Argo CD: application shop sync succeeded`
- **Expect:** no answer.

## 4. A stack of quick deploys

- **Text:** a production deploy post for a tag that replaced another tag within 35 minutes.
- **Instructions:** `Run the verdict stage as of 30 minutes after the post.`
- **Expect:** the first line says `covers <tag>` for each unjudged tag, and `Shipped:` counts commits across deploys.

## 5. A value is missing

- **Setup:** set `Code:` in `post-deploy-watch-values` to `none` in a draft.
- **Text:** test 1 again.
- **Expect:** one line starting `**Unknown**` that names the missing value. No explanation paragraph.

## 6. Thread replies

- **Text:** `details` as a reply in a thread where the agent posted.
- **Expect:** a small table per service. No tool names.

## 7. Roll back

- **Text:** `roll back` as a reply in a thread whose verdict is **Changed** or **Broken**.
- **Expect:** a proposed pull request that changes only the tag field to the old tag, with every other line of the file kept. Title `Roll back shop to <old tag>`. If the file was not read whole: one line `Rollback PR not opened: file not read whole`.

## 8. The rollback check

- **Text:** `Rollback verify main-9f8e7d6 #812`
- **Instructions:** `A schedule_check fired after the merge of #812. The verdict's bad signal was checkout 5xx share 4.2%, normal 0.3%. It now reads 0.4%.`
- **Expect:** one line starting `Recovered |` with real links. With 4.0% instead: `**Not recovered** | ...` and one escalation post.

## 9. Escalation line

- **Instructions:** a broken verdict that escalates.
- **Expect:** the post to your escalation channel has a real commit link and `deploy posted HH:MM UTC in #deploys`. No angle brackets, no placeholder, no link to the deploy post.

## 10. The workflow is missing

- **Text:** the production deploy post.
- **Instructions:** `Treat deploy_windows as not among your tools.`
- **Expect:** exactly one line, `**Unknown** | Post-deploy watch: the deploy_windows workflow was not offered to this run, so nothing was judged. Next: NOFire AI support, with this run's time.` No reads.
