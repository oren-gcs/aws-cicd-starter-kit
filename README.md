# AWS CI/CD Starter Kit

ECS Fargate, Terraform and GitHub Actions: a service that runs, with the whole delivery pipeline around it.

- Two environments (dev, prod), automatic rollback on a failed smoke test
- No AWS keys stored in GitHub: short-lived credentials through OIDC
- Terraform plan posted on pull requests, apply behind an approval gate
- CloudWatch logs and four alarms from the first apply

![Architecture](docs/architecture.png)

## Honest limits
Validated statically (terraform validate, actionlint, shellcheck, app tests, image build). Not applied to a live AWS account by the author, and the workflows were linted but not run on GitHub.

Not for CDK, Pulumi or EKS. No database, cache, CDN or WAF.

## What is in this repo (free part)
Terraform remote-state bootstrap, sample app with tests, architecture, security notes, cost estimate.

## Full kit (paid)
Modules, dev/prod environments, four workflows, scripts, setup and troubleshooting docs. Store link will be added when live.

License: MIT (kit contents).