# Validation

Built and checked on 2026-12-07 with Terraform v1.8.2 on Windows, by `build_aws_cicd_v2.py`.

**Static validation only. Nothing in this kit was applied to a live AWS account by the author.**

26 passed, 0 failed, 1 skipped (tool unavailable or timed out).

| Check | Result | Exit code |
|---|---|---|
| terraform fmt (apply) | PASS | 0 |
| terraform fmt -check -recursive | PASS | 0 |
| terraform init -backend=false [terraform/bootstrap] | PASS | 0 |
| terraform validate [terraform/bootstrap] | PASS | 0 |
| terraform init -backend=false [terraform/envs/dev] | PASS | 0 |
| terraform validate [terraform/envs/dev] | PASS | 0 |
| terraform init -backend=false [terraform/envs/prod] | PASS | 0 |
| terraform validate [terraform/envs/prod] | PASS | 0 |
| actionlint (4 workflows) | PASS | 0 |
| yaml parse (workflows, composite action, compose) | PASS | 0 |
| python unittest (app) | PASS | 0 |
| bash -n scripts/bootstrap.sh | PASS | 0 |
| bash -n scripts/deploy.sh | PASS | 0 |
| bash -n scripts/rollback.sh | PASS | 0 |
| bash -n scripts/teardown.sh | PASS | 0 |
| shellcheck (docker koalaman/shellcheck:stable) | PASS | 0 |
| docker build app (tests run inside the build) | PASS | 0 |
| docker run (read-only, cap-drop ALL, non-root) | PASS | 0 |
| curl /healthz | PASS | 0 |
| curl / | PASS | 0 |
| container user id | PASS | 0 |
| trivy version | PASS | 0 |
| trivy config, as in ci.yml (HIGH,CRITICAL, exit 1, .trivyignore) | PASS | 0 |
| trivy config without the ignore file (shows the 4 accepted findings; exit 1 expected) | PASS | 1 |
| ruff version | PASS | 0 |
| ruff check app (the lint step of ci.yml) | PASS | 0 |
| trivy image scan of the sample app, as in ci.yml | SKIP | 1 |

## What these checks do and do not show

- `terraform validate` proves the configuration is internally consistent against the AWS provider schema. It does not call AWS.
- `actionlint` checks workflow syntax and expressions. The workflows were not run on GitHub. The composite action in `.github/actions/ecs-deploy` was only parsed as YAML; actionlint does not lint action files.
- The sample app was built with Docker, started read-only as a non-root user, and answered on `/healthz`.
- The configuration scan passes with four accepted findings, listed with reasons in `.trivyignore` and `docs/security.md`.
- A SKIP means the tool could not be obtained on the build machine; that check was not run.
