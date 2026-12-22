[English](README.md) · **Português** · [Español](README.es.md)

# Testes de carga progressiva na AWS

Laboratório para observar como uma API HTTP se comporta à medida que o tráfego aumenta. O Grafana k6 gera as requisições, o Amazon API Gateway as encaminha à AWS Lambda e o Amazon CloudWatch fornece logs e métricas. A infraestrutura é definida com AWS SAM.

A API usa autorização IAM. O teste aumenta a taxa de chegada para 2, 5 e 10 requisições por segundo ao longo de 50 segundos e avalia latência, taxa de erros e respostas válidas. Esses são os parâmetros e critérios de aceitação. Os resultados medidos na AWS dependerão do ambiente implantado.

[Guia de arquitetura, implantação, teste de carga e remoção](aws-lab/README.pt-BR.md)

## Exercícios originais

Os três scripts k6 na raiz são os exercícios originais de taxa de chegada constante de 10, 50 e 100 iterações por segundo. Eles usam um endpoint público de demonstração e foram preservados como referências de estudo. Execute o novo laboratório contra a sua própria stack AWS usando o guia acima.
