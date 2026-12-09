# Module validation and scaffolding helpers

Notes on two fleet-side helpers that check and scaffold OpenTofu modules the same way this repo's CI does: a module that passes `hg-tofu-validate` also passes `tofu fmt`, `validate`, `tflint` and `tofu test` here. The helpers themselves live in a private tooling repo; this page records their contract so a module author can reproduce it with plain `tofu` and `tflint`.

## hg-tofu-validate DIR [--json] [--require-tflint] [--allow-no-tests]

Read-only. One line per check, in order: `fmt` (`tofu fmt -check -recursive`), `init` (`-backend=false -input=false`), `validate`,
`tflint` (SKIPPED when absent, FAIL under `--require-tflint`), `test` (`tofu test` when `tests/*.tftest.hcl` or a root `*.tftest.hcl`
exist; none is a FAIL unless `--allow-no-tests`). Final `VERDICT: PASS|FAIL|UNKNOWN`; exit 0, 1, 3 (usage 64). FAIL beats UNKNOWN beats PASS.

- Runs only `tofu version|fmt|init|validate|test`; never plan, apply, destroy, import or a state subcommand (allowlist in code, asserted by the suite).
- Works on a copy of DIR in a scratch directory it removes (also on SIGTERM/SIGINT/SIGHUP and on timeout), so DIR stays byte-identical.
  Consequence: a relative `source = "../sibling"` outside DIR does not resolve and shows as an init FAIL.
- tofu runs with an allowlisted environment (`PATH`, `LANG`, `LC_ALL`, `LC_CTYPE`, `TZ`) plus a scratch `HOME`, `TMPDIR`, `TF_DATA_DIR` and an empty
  CLI config; no `AWS_*`, `GOOGLE_*`, `CLOUDSDK_*`, `ARM_*`, `TF_VAR_*`, `TF_TOKEN_*`, `CLOUDFLARE_*`, `ANTHROPIC_*`.
- Missing or non-runnable `tofu`, unreadable DIR, a timeout (`HG_TOFU_VALIDATE_TIMEOUT_S`, default 600) or an exit the check does not define is UNKNOWN.
  tflint exit 2 is FAIL, any other non-zero is UNKNOWN; it never runs `tflint --init` (no network).

## hg-tofu-module-new NAME DEST --purpose "..." [--apply] [--json]

Dry run lists the files. `--apply` renders into a staging directory beside DEST, renames it into place, reads every file back, then runs
`hg-tofu-validate` and exits with its verdict. Exit 65 refuses an existing DEST (file, directory or dangling link), a NAME that is not kebab-case
(2-41 chars), a DEST outside the current git work tree (dot-dot and symlink escapes resolved) or inside `.git`, or a cwd outside any work tree;
70 a failed read-back; 64 usage. The purpose is one line of at most 300 characters and is substituted as data in a single pass.
