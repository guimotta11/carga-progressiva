[English](README.md) · **Português** · [Español](README.es.md)

# Testes de carga progressiva na AWS

[![Validação do laboratório AWS](https://github.com/guimotta11/carga-progressiva/actions/workflows/aws-lab.yml/badge.svg?event=pull_request)](https://github.com/guimotta11/carga-progressiva/actions/workflows/aws-lab.yml)

Laboratório para observar como uma API HTTP se comporta à medida que o tráfego aumenta. O Grafana k6 gera as requisições, o Amazon API Gateway as encaminha à AWS Lambda e o Amazon CloudWatch fornece logs e métricas. A infraestrutura é definida com AWS SAM.

A API usa autorização IAM. O teste aumenta a taxa de chegada para 2, 5 e 10 requisições por segundo ao longo de 50 segundos e avalia latência, taxa de erros e respostas válidas. Os critérios de aceitação estão descritos no guia. Os resultados da primeira execução na AWS estão registrados abaixo.

[Guia de arquitetura, implantação, teste de carga e remoção](aws-lab/README.pt-BR.md)

## Resultados dos testes na AWS

O teste foi executado em 22 de dezembro de 2026 (UTC), na região `us-east-2`, usando o commit `86e8690`. O cenário progressivo de 50 segundos atendeu aos quatro critérios de aceitação do k6.

### k6

| Métrica do k6 | Resultado |
|---|---:|
| Requisições HTTP | 258 (incluindo uma requisição preliminar) |
| Iterações de carga | 257 |
| Verificações de respostas válidas | 257/257 (100%) |
| Falhas HTTP durante a carga | 0% |
| Duração média das requisições HTTP durante a carga | 234,54 ms |
| Duração p95 das requisições HTTP durante a carga | 267,17 ms |
| Iterações descartadas | 0 |

### CloudWatch

| Métrica do CloudWatch | Resultado |
|---|---:|
| Requisições no API Gateway | 258 |
| Erros 4xx / 5xx do API Gateway | 0 / 0 |
| Latência p95 do API Gateway | 85,20 ms |
| Latência de integração p95 | 69,55 ms |
| Invocações da Lambda | 258 |
| Erros / throttles da Lambda | 0 / 0 |
| Duração média da Lambda | 52,20 ms |
| Duração p95 da Lambda | 54,63 ms |

O CloudWatch registrou HTTP 200 nas 258 requisições e confirmou a correspondência dos 258 IDs de requisição entre os logs do API Gateway e da Lambda. A stack e o bucket de implantação foram removidos após a coleta dos resultados. [Registro completo da validação no PR #1](https://github.com/guimotta11/carga-progressiva/pull/1)

## Exercícios originais

Os três scripts k6 na raiz são os exercícios originais de taxa de chegada constante de 10, 50 e 100 iterações por segundo. Eles usam um endpoint público de demonstração e foram preservados como referências de estudo. Execute o novo laboratório contra a sua própria stack AWS usando o guia acima.
