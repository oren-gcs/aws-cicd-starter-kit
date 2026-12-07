# Architecture

![Architecture](architecture.png)

```mermaid
flowchart LR
  dev[Developer] -->|push / pull request| gh[GitHub Actions]
  gh -->|OIDC token, no stored keys| sts[AWS STS]
  sts --> roles[deploy / plan / apply roles]
  roles -->|push image| ecr[(ECR)]
  roles -->|new task definition, update service| ecs
  roles -->|plan / apply| state[(S3 state + DynamoDB lock, KMS)]

  user[Users] -->|HTTP 80 / HTTPS 443| alb[Application Load Balancer<br/>public subnets, 2 AZs]
  alb -->|port 8080, load balancer only| ecs[ECS Fargate service<br/>autoscaling 1..N tasks]
  ecs -->|pull| ecr
  ecs --> logs[CloudWatch Logs]
  ecs -. metrics .-> alarms[CloudWatch alarms] --> sns[SNS topic]
  alb -. metrics .-> alarms
```

## Request path

1. Traffic reaches the load balancer in the public subnets on port 80, or 443 once `certificate_arn` is set.
2. The load balancer forwards to healthy tasks on port 8080. The tasks' security group accepts that port from the load balancer's security group and from nothing else.
3. Tasks send logs to CloudWatch and reach ECR and AWS APIs over outbound HTTPS only.

## Where the tasks run

| | dev | prod |
|---|---|---|
| Subnets | public, with a public IP | private |
| Outbound path | internet gateway | one NAT gateway |
| Inbound | load balancer only | load balancer only |
| Capacity | Fargate Spot | Fargate |

A public IP in dev does not make the tasks reachable: the security group is what decides, and it only admits the load balancer. The reason for the difference is cost, see `cost.md`.

## Delivery path

- **App:** `deploy` builds the image tagged with the commit SHA, pushes it to an immutable repository, registers a new task definition revision with that image, updates the service and waits for it to be stable. Then it calls `/healthz` through the load balancer. If any step fails it points the service back at the revision that was running before.
- **A second safety net:** the ECS deployment circuit breaker rolls back on its own when new tasks never become healthy.
- **Infrastructure:** a pull request gets `terraform plan` as a comment, produced with a read-only role. After merge, `terraform-apply` plans again and applies exactly that plan, behind environment approval.

## Who owns what

Terraform owns the service but ignores two of its fields: the task definition (the pipeline registers revisions) and the task count (autoscaling changes it). To change CPU, memory or environment variables, change Terraform and apply; the next deploy picks the new revision up as its base.
