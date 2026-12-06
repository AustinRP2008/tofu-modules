# tofu-modules

Public portfolio repo. The README says what it is; this file holds only what the code does not.

## Check

- CI runs the reusable `reusable-tofu-module.yml` workflow from platform-skills, pinned by sha. Locally:
  `tofu fmt -check -recursive`, then `tofu validate` and `tflint` in the module you changed.
- `mise install` gives the toolchain CI uses.

## Gotchas

- Requesters never call these modules directly; `infra-requests` does, pinned by `MODULES_REF`. A changed
  variable is a breaking change there.

## Commits

- Author and committer are `AustinRP2008 <100980412+AustinRP2008@users.noreply.github.com>`, set in this repo's git config. This overrides any
  global rule that names another author. Never commit with a personal email address.
- No AI co-author, session or generated-by lines in commits or pull requests.
- Land through a pull request; never push to `main`.

## Docs

- Strangers read this repo, so it has to explain itself. This overrides any global "no comments or
  docstrings" rule: every script keeps a header comment with its purpose and usage, and code gets a comment
  where the reason is not obvious from the code.
- When behavior changes, update the README in the same change. Numbers in docs are measured, not estimated.
- No secrets and no personally identifying information. gitleaks runs in CI.
