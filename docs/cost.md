# Cost

Estimates, not quotes. They use us-east-1 on-demand list prices as the author knew them in December 2026, 730 hours per month, and almost no traffic. Check the AWS Pricing Calculator for your region before you rely on them.

## Unit prices used

| Item | Price |
|---|---|
| Fargate vCPU | $0.04048 per hour |
| Fargate memory | $0.004445 per GB-hour |
| Application Load Balancer | $0.0225 per hour, plus capacity units |
| NAT gateway | $0.045 per hour, plus $0.045 per GB |
| Public IPv4 address | $0.005 per hour |
| KMS key | $1 per month |
| CloudWatch alarm | $0.10 per month |
| CloudWatch Logs ingestion | $0.50 per GB |

## dev (as shipped)

| Item | Calculation | Per month |
|---|---|---|
| 1 task, 0.25 vCPU / 0.5 GB, on-demand rate | (0.25 x 0.04048 + 0.5 x 0.004445) x 730 | $9.01 |
| Load balancer | 0.0225 x 730 | $16.43 |
| Public IPv4: 2 for the load balancer, 1 for the task | 3 x 0.005 x 730 | $10.95 |
| 4 alarms | 4 x 0.10 | $0.40 |
| **Total** | | **about $37** |

dev runs on Fargate Spot, which is billed below the on-demand rate used above; the discount varies, so it is not counted.

## prod (as shipped)

| Item | Calculation | Per month |
|---|---|---|
| 2 tasks, 0.5 vCPU / 1 GB | 2 x (0.5 x 0.04048 + 1 x 0.004445) x 730 | $36.04 |
| Load balancer | 0.0225 x 730 | $16.43 |
| NAT gateway | 0.045 x 730 | $32.85 |
| Public IPv4: 2 for the load balancer, 1 for the NAT gateway | 3 x 0.005 x 730 | $10.95 |
| 4 alarms | 4 x 0.10 | $0.40 |
| **Total before traffic** | | **about $97** |

## Shared, once per account

| Item | Per month |
|---|---|
| KMS key for state | $1.00 |
| State bucket and lock table | cents |

## Not included above

Data transfer out, NAT data processing, load balancer capacity units under real traffic, log volume, Container Insights (on in prod), ECR storage beyond the free allowance, and autoscaling above the minimum task count.

## Ways to pay less

- **Stop dev at night:** `aws ecs update-service --desired-count 0` stops the task but leaves the load balancer running (about $24 with its two addresses). To pay nothing, destroy dev and recreate it; that is what `scripts/teardown.sh dev` is for.
- **Drop the NAT gateway in prod:** set `enable_nat_gateway = false`. Tasks then run in public subnets like dev. You save about $33 and give up private subnets.
- **Shorter log retention:** `log_retention_days`.
