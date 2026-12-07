# Security notes

## What the kit does

- **No long-lived AWS keys in GitHub.** Workflows exchange a short-lived OIDC token for a role session.
- **Each role trusts one narrow subject.** The trust policies use the repository plus a branch, an environment or the pull request event. The module rejects a subject that ends in a bare wildcard.
- **The deploy role can do five things:** log in to ECR, push to one repository, register task definitions, update one service, and pass that service's two roles to ECS tasks only. It cannot read state, change IAM or touch other services.
- **The plan role is read-only** (the AWS `ReadOnlyAccess` policy, plus the state lock and decrypt permissions).
- **State is encrypted** with a customer KMS key with rotation, versioned, locked, and the bucket refuses plain HTTP.
- **The tasks accept traffic from the load balancer only** and can open outbound connections on 443 only.
- **The container** runs as a non-root user with a read-only root filesystem. Image tags are immutable and images are scanned on push.
- **The load balancer** drops invalid headers and uses a TLS 1.3 / 1.2 policy once a certificate is set.
- **The default security group** of the VPC has no rules.

## What you should decide

**The apply role is broad.** Applying this stack creates IAM roles, so the role that runs `terraform apply` needs IAM write access, and the default is `AdministratorAccess`. What limits it is the trust policy: only a job running in the `<env>-infra` GitHub environment can assume it. That environment must have required reviewers and be limited to `main`, or anyone who can push a workflow can become administrator. To narrow the role, set `terraform_apply_policy_arns` to your own policy and add an IAM permissions boundary.

**The plan role can read your account.** `ReadOnlyAccess` includes reading most data. Any pull request from a branch of your repository can use it. Pull requests from forks are skipped by the workflow's `if` condition. If your repository has untrusted collaborators, replace the managed policy with a narrower one.

**Who can push to main can deploy to dev.** Protect the branch.

**Pin the actions.** The workflows reference actions by version tag (`@v4`). A tag can be moved. If that matters to you, replace each tag with the commit SHA you reviewed. The same goes for the scanner and linter images in `ci.yml` and the base image in the Dockerfile, which can be pinned by digest.

## Not included

- VPC flow logs and load balancer access logs
- AWS WAF
- KMS encryption for CloudWatch Logs, ECR and the SNS topic (they use the AWS-owned defaults; the alarm topic is unencrypted because CloudWatch alarms cannot publish to a topic that uses the AWS-managed SNS key)
- One NAT gateway per availability zone
- ECS Exec (off)
- GuardDuty, Security Hub, AWS Config

## Accepted scanner findings

The configuration scan in `ci.yml` fails on any HIGH or CRITICAL finding except four that are design decisions, listed in `.trivyignore`: the load balancer is public, port 80 stays open (HTTP until a certificate is set, a redirect afterwards), the alarm topic is unencrypted, and tasks may open outbound connections on 443 to any address. Delete a line from that file to enforce the check.

## Before production

1. Set `certificate_arn`. Without it the service is plain HTTP.
2. Set `alarm_email` or subscribe your paging tool to the alarm topic, and confirm the subscription.
3. Add reviewers to `prod` and `prod-infra`.
4. Decide on the apply role policy.
5. Read the plan.
