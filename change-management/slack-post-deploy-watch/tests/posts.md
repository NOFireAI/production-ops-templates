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
