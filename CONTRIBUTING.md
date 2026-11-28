# Contributing

Thank you for helping. This page explains how to propose a template and what a pull request needs.

## Propose a template

1. Open an issue first. Describe the job, its trigger, the tools it uses, and what a person does today without it.
2. Wait for a maintainer to agree on the scope and the name before you build it.

## Build it on a real account first

A template starts as an agent that runs on a real account for at least a week. Then you export it:

1. Read the agent, its skills and its workflows with the NOFire AI MCP server (`nofire_get_agent`, `nofire_get_skill`, `nofire_get_workflow`, `nofire_list_test_cases`).
2. Move every account fact into the `*-values` skill. See [`FORMAT.md`](FORMAT.md).
3. Replace real names in examples and test cases with made-up ones.

## Checks a pull request must pass

- `python3 scripts/check.py` passes: frontmatter, sizes, no fenced blocks in skills, valid JSON, no em dashes.
- `nofire_check_agent`, `nofire_check_skill` and `nofire_check_workflow` report no errors.
- Every workflow case runs with `nofire_run_workflow_test` and ends with its `expected_outcome`. Cases with `expect` return those fields.
- Every test in `tests/posts.md` was run on a draft. Paste the replies in the pull request description.
- The template README has: an example message, what it does, what it needs, files, install, change, upgrade and limits.
- A new template is added to the table in `README.md` and to `CHANGELOG.md`.

## Writing rules

- Short sentences, active voice, no em dashes, no emoji.
- Slack messages follow `terse-voice`: one line when healthy, four lines or fewer for a finding.
- Each threshold says where it comes from.

## License

By contributing, you agree that your contributions are licensed under the [Apache License 2.0](LICENSE).
