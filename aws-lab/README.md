**English** · [Português](README.pt-BR.md) · [Español](README.es.md)

# AWS load testing lab

```mermaid
flowchart LR
    K["Grafana k6 · SigV4"] --> A["Amazon API Gateway"]
    A --> L["AWS Lambda · Python"]
    A --> C["Amazon CloudWatch"]
    L --> C
```

The IAM-protected `GET /lab/work` endpoint waits for 50 ms in Lambda to simulate a small, repeatable workload without external services. It returns HTTP 200 with a fixed JSON response. API Gateway and Lambda send logs to CloudWatch, with seven-day retention for both log groups.

API Gateway has a throttling rate of 20 requests per second and a burst of 40. These settings are best-effort throttling targets. [HTTP API throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-throttling.html)

## Prerequisites

- AWS CLI v2, AWS SAM CLI, Python 3.10 or newer, and Grafana k6.
- AWS CLI access to a lab account. The deployment identity needs permissions to create the template's resources, including the Lambda IAM role and API access logging. The identity running k6 needs CloudFormation stack read access and `execute-api:Invoke` on the test route.
- Use temporary credentials where possible. The runner obtains credentials through the AWS CLI and supplies them to the k6 child process without printing or storing them. k6 loads a pinned Grafana SigV4 library over HTTPS. [Signing requests in k6](https://grafana.com/docs/k6/latest/javascript-api/jslib/aws/signaturev4/)

Run the following commands from `aws-lab`. Use the same AWS profile and Region throughout. The examples use `us-east-2`. To use a named profile, add `--profile PROFILE_NAME` to the AWS CLI, SAM and Python runner commands.

## Validate locally

```sh
python -m unittest discover -s tests -v
sam validate --lint --region us-east-2
k6 inspect k6/load.js
```

The Python unit tests cover the Lambda response and the load-test runner. The k6 inspection checks the scenario configuration and loads the signature library without sending test traffic.

## Deploy

```sh
sam deploy --guided --stack-name carga-progressiva-lab --region us-east-2 --capabilities CAPABILITY_IAM
aws cloudformation describe-stacks --stack-name carga-progressiva-lab --region us-east-2 --query "Stacks[0].Outputs" --output table
```

Accept the IAM capability during the guided deployment. The Lambda code uses only the Python standard library, so a separate build step is unnecessary.

Record the stack outputs `WorkUrl`, `ApiId`, `ApiLogGroup`, `FunctionName`, and `FunctionLogGroup`.

## Run the load test

```sh
python run_load.py --stack-name carga-progressiva-lab --region us-east-2
```

The runner reads `WorkUrl` from the specified CloudFormation stack. k6 signs the request for the IAM-authorized endpoint with SigV4 and sends a preflight request before starting the load. It aborts if that response is not the expected JSON.

The short scenario includes three plateaus of 2, 5, and 10 iterations per second, transitions between the plateaus, and a ramp down. Each iteration issues one GET request. The configured load duration is 50 seconds, with up to 20 virtual users. [Arrival rate executor](https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/ramping-arrival-rate/)

### Acceptance criteria

| Metric | Threshold |
|---|---|
| Failed HTTP requests during load | Less than 1% |
| 95th percentile of HTTP request duration during load | Below 1,000 ms |
| Checks for the expected JSON response | More than 99% passed |
| Dropped iterations | Zero |

The preflight HTTP metrics are excluded from the two load-specific HTTP thresholds. A dropped iteration means k6 could not start a scheduled iteration. Save the final k6 summary to compare subsequent runs. [k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)

## Observe CloudWatch

Replace `API_LOG_GROUP` and `FUNCTION_LOG_GROUP` with the stack output values.

```sh
aws logs tail "API_LOG_GROUP" --region us-east-2 --since 10m
aws logs tail "FUNCTION_LOG_GROUP" --region us-east-2 --since 10m
```

The API access logs contain request IDs, status codes and latency fields. Lambda records the same API request ID, the nominal workload and its measured duration. In the CloudWatch Metrics console, review these metrics over the test interval. Allow a few minutes for metric delivery.

- **API Gateway** (`AWS/ApiGateway`), filter by the API ID and `lab` stage. Review `Count`, `4xx`, `5xx`, `Latency`, and `IntegrationLatency`.
- **Lambda** (`AWS/Lambda`), filter by the function name. Review `Invocations`, `Errors`, `Duration`, and `Throttles`.

The k6 request duration measures the response from the client's perspective. The AWS latency and duration metrics isolate different portions of the request path. [HTTP API metrics](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-metrics.html)

## Cleanup

The deployed resources may incur charges. After collecting the results, remove the test stack and the application's packaged artifacts through SAM.

```sh
sam delete --stack-name carga-progressiva-lab --region us-east-2
```

Confirm that the stack and its two log groups have been removed. An AWS SAM shared staging bucket may remain if it is used for other deployments.
