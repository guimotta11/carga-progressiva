[English](README.md) · **Português** · [Español](README.es.md)

# Laboratório de testes de carga na AWS

```mermaid
flowchart LR
    K["Grafana k6 · SigV4"] --> A["Amazon API Gateway"]
    A --> L["AWS Lambda · Python"]
    A --> C["Amazon CloudWatch"]
    L --> C
```

O endpoint `GET /lab/work`, protegido por IAM, espera 50 ms na Lambda para simular uma carga pequena e reproduzível sem serviços externos. Ele retorna HTTP 200 com um JSON fixo. API Gateway e Lambda enviam logs ao CloudWatch, com retenção de sete dias nos dois grupos de logs.

O API Gateway tem taxa de limitação de 20 requisições por segundo e capacidade de rajada de 40. Esses parâmetros são metas de limitação aplicadas em regime de melhor esforço. [Limitação de tráfego em APIs HTTP](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-throttling.html)

## Pré-requisitos

- AWS CLI v2, AWS SAM CLI, Python 3.10 ou superior e Grafana k6.
- Acesso via AWS CLI a uma conta de laboratório. A identidade de implantação precisa de permissões para criar os recursos do template, incluindo o papel IAM da Lambda e a configuração dos logs de acesso da API. A identidade que executa o k6 precisa de permissão de leitura da stack do CloudFormation e de `execute-api:Invoke` na rota de teste.
- Sempre que possível, use credenciais temporárias. O script de execução obtém as credenciais pela AWS CLI e as fornece ao subprocesso do k6 sem exibi-las ou armazená-las. O k6 carrega uma versão fixa da biblioteca SigV4 do Grafana via HTTPS. [Assinatura de requisições no k6](https://grafana.com/docs/k6/latest/javascript-api/jslib/aws/signaturev4/)

Execute os comandos abaixo na pasta `aws-lab`. Use o mesmo perfil e região durante todo o procedimento. Os exemplos usam `us-east-2`. Para usar um perfil nomeado, acrescente `--profile PROFILE_NAME` aos comandos da AWS CLI, do SAM e do script Python.

## Validar localmente

```sh
python -m unittest discover -s tests -v
sam validate --lint --region us-east-2
k6 inspect k6/load.js
```

Os testes unitários em Python verificam a resposta da Lambda e o script que executa o teste de carga. A inspeção do k6 verifica a configuração do cenário e carrega a biblioteca de assinatura sem enviar tráfego de teste.

## Implantar

```sh
sam deploy --guided --stack-name carga-progressiva-lab --region us-east-2 --capabilities CAPABILITY_IAM
aws cloudformation describe-stacks --stack-name carga-progressiva-lab --region us-east-2 --query "Stacks[0].Outputs" --output table
```

Aceite a capacidade IAM durante a implantação guiada. O código da Lambda usa apenas a biblioteca padrão do Python, dispensando uma etapa separada de build.

Anote as saídas da stack `WorkUrl`, `ApiId`, `ApiLogGroup`, `FunctionName` e `FunctionLogGroup`.

## Executar o teste de carga

```sh
python run_load.py --stack-name carga-progressiva-lab --region us-east-2
```

O script lê `WorkUrl` na stack do CloudFormation especificada. O k6 assina a requisição para o endpoint protegido por IAM com SigV4 e envia uma requisição preliminar antes de iniciar a carga. O teste é interrompido se a resposta não contiver o JSON esperado.

O cenário curto inclui três patamares de 2, 5 e 10 iterações por segundo, transições entre os patamares e redução final. Cada iteração envia uma requisição GET. A duração configurada é de 50 segundos, com até 20 usuários virtuais. [Executor de taxa de chegada crescente](https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/ramping-arrival-rate/)

### Critérios de aceitação

| Métrica | Limite |
|---|---|
| Falhas nas requisições HTTP durante a carga | Menos de 1% |
| Percentil 95 da duração das requisições HTTP durante a carga | Abaixo de 1.000 ms |
| Verificações do JSON esperado | Mais de 99% aprovadas |
| Iterações descartadas | Zero |

As métricas HTTP da requisição preliminar ficam fora dos dois limites HTTP específicos da carga. Uma iteração descartada significa que o k6 não conseguiu iniciar uma iteração agendada. Salve o resumo final do k6 para comparar futuras execuções. [Critérios de aceitação no k6](https://grafana.com/docs/k6/latest/using-k6/thresholds/)

## Observar o CloudWatch

Substitua `API_LOG_GROUP` e `FUNCTION_LOG_GROUP` pelos valores retornados pela stack.

```sh
aws logs tail "API_LOG_GROUP" --region us-east-2 --since 10m
aws logs tail "FUNCTION_LOG_GROUP" --region us-east-2 --since 10m
```

Os logs de acesso da API contêm IDs de requisição, códigos de status e campos de latência. A Lambda registra o mesmo ID de requisição da API, a carga nominal e sua duração medida. No console de métricas do CloudWatch, consulte as seguintes métricas no intervalo do teste. Aguarde alguns minutos para que as métricas apareçam.

- **API Gateway** (`AWS/ApiGateway`), filtre pelo ID da API e pelo estágio `lab`. Consulte `Count`, `4xx`, `5xx`, `Latency` e `IntegrationLatency`.
- **Lambda** (`AWS/Lambda`), filtre pelo nome da função. Consulte `Invocations`, `Errors`, `Duration` e `Throttles`.

A duração registrada pelo k6 mede a resposta da perspectiva do cliente. As métricas de latência e de duração da AWS medem trechos distintos do caminho da requisição. [Métricas de APIs HTTP](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-metrics.html)

## Remover os recursos

Os recursos implantados podem gerar cobranças. Depois de coletar os resultados, remova a stack de teste e os artefatos empacotados da aplicação pelo SAM.

```sh
sam delete --stack-name carga-progressiva-lab --region us-east-2
```

Confirme que a stack e seus dois grupos de logs foram removidos. Um bucket compartilhado de implantação do AWS SAM pode permanecer se for usado em outras implantações.
