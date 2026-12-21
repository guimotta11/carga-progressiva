**English** · [Português](README.pt-BR.md) · [Español](README.es.md)

# Progressive Load Testing on AWS

A lab for observing how an HTTP API behaves as traffic increases. Grafana k6 generates the requests, Amazon API Gateway routes them to AWS Lambda, and Amazon CloudWatch provides logs and metrics. The infrastructure is defined with AWS SAM.

The API uses IAM authorization. The test increases the arrival rate to 2, 5, and 10 requests per second over 50 seconds and evaluates response times, error rates, and valid responses. These are test settings and acceptance criteria. Measured AWS results will depend on the deployed environment.

[Architecture, deployment, load testing, and cleanup guide](aws-lab/README.md)

## Original exercises

The three root-level k6 scripts are the original exercises for constant arrival rates of 10, 50, and 100 iterations per second. They use a public demonstration endpoint and are preserved as learning references. Run the new lab against your own AWS stack using the guide above.
