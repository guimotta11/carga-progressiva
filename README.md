**English** · [Português](README.pt-BR.md) · [Español](README.es.md)

# Progressive Load Testing on AWS

[![AWS lab validation](https://github.com/guimotta11/carga-progressiva/actions/workflows/aws-lab.yml/badge.svg?event=pull_request)](https://github.com/guimotta11/carga-progressiva/actions/workflows/aws-lab.yml)

A lab for observing how an HTTP API behaves as traffic increases. Grafana k6 generates the requests, Amazon API Gateway routes them to AWS Lambda, and Amazon CloudWatch provides logs and metrics. The infrastructure is defined with AWS SAM.

The API uses IAM authorization. The test increases the arrival rate to 2, 5, and 10 requests per second over 50 seconds and evaluates response times, error rates, and valid responses. The acceptance criteria are described in the lab guide. The results of the first AWS run are recorded below.

[Architecture, deployment, load testing, and cleanup guide](aws-lab/README.md)

## AWS test results

The test ran on 2026-12-22 (UTC) in `us-east-2` using commit `86e8690`. The 50-second progressive scenario passed all four k6 thresholds.

### k6

| k6 metric | Result |
|---|---:|
| HTTP requests | 258 (including one preflight) |
| Load iterations | 257 |
| Valid response checks | 257/257 (100%) |
| Failed HTTP requests during load | 0% |
| Average HTTP request duration during load | 234.54 ms |
| p95 HTTP request duration during load | 267.17 ms |
| Dropped iterations | 0 |

### CloudWatch

| CloudWatch metric | Result |
|---|---:|
| API Gateway request count | 258 |
| API Gateway 4xx / 5xx | 0 / 0 |
| API Gateway latency p95 | 85.20 ms |
| Integration latency p95 | 69.55 ms |
| Lambda invocations | 258 |
| Lambda errors / throttles | 0 / 0 |
| Average Lambda duration | 52.20 ms |
| Lambda duration p95 | 54.63 ms |

CloudWatch recorded HTTP 200 for all 258 requests and matched all 258 request IDs between the API Gateway and Lambda logs. The test stack and deployment bucket were removed after collecting the results. [Full validation record in PR #1](https://github.com/guimotta11/carga-progressiva/pull/1)

## Original exercises

The three root-level k6 scripts are the original exercises for constant arrival rates of 10, 50, and 100 iterations per second. They use a public demonstration endpoint and are preserved as learning references. Run the new lab against your own AWS stack using the guide above.
