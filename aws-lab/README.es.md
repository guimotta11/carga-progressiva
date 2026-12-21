[English](README.md) · [Português](README.pt-BR.md) · **Español**

# Laboratorio de pruebas de carga en AWS

```mermaid
flowchart LR
    K["Grafana k6 · SigV4"] --> A["Amazon API Gateway"]
    A --> L["AWS Lambda · Python"]
    A --> C["Amazon CloudWatch"]
    L --> C
```

El endpoint `GET /lab/work`, protegido por IAM, espera 50 ms en Lambda para simular una carga pequeña y reproducible sin servicios externos. Devuelve HTTP 200 con un JSON fijo. API Gateway y Lambda envían registros a CloudWatch, con una retención de siete días en ambos grupos de registros.

API Gateway tiene una tasa de limitación de 20 solicitudes por segundo y una capacidad de ráfaga de 40. Estos valores son objetivos de limitación que se aplican con el mejor esfuerzo posible. [Limitación del tráfico de APIs HTTP](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-throttling.html)

## Requisitos previos

- AWS CLI v2, AWS SAM CLI, Python 3.10 o posterior y Grafana k6.
- Acceso mediante AWS CLI a una cuenta de laboratorio. La identidad de despliegue necesita permisos para crear los recursos de la plantilla, incluidos el rol de IAM de Lambda y la configuración de los registros de acceso de la API. La identidad que ejecuta k6 necesita permiso de lectura de la pila de CloudFormation y `execute-api:Invoke` en la ruta de prueba.
- Siempre que sea posible, usa credenciales temporales. El script obtiene las credenciales mediante AWS CLI y las proporciona al proceso hijo de k6 sin mostrarlas ni almacenarlas. k6 carga una versión fija de la biblioteca SigV4 de Grafana mediante HTTPS. [Firma de solicitudes en k6](https://grafana.com/docs/k6/latest/javascript-api/jslib/aws/signaturev4/)

Ejecuta los siguientes comandos desde `aws-lab`. Usa el mismo perfil y región durante todo el procedimiento. Los ejemplos usan `us-east-2`. Para usar un perfil con nombre, añade `--profile PROFILE_NAME` a los comandos de AWS CLI, SAM y el script de Python.

## Validar localmente

```sh
python -m unittest discover -s tests -v
sam validate --lint --region us-east-2
k6 inspect k6/load.js
```

Las pruebas unitarias de Python verifican la respuesta de Lambda y el script que ejecuta las pruebas de carga. La inspección de k6 verifica la configuración del escenario y carga la biblioteca de firma sin enviar tráfico de prueba.

## Desplegar

```sh
sam deploy --guided --stack-name carga-progressiva-lab --region us-east-2 --capabilities CAPABILITY_IAM
aws cloudformation describe-stacks --stack-name carga-progressiva-lab --region us-east-2 --query "Stacks[0].Outputs" --output table
```

Acepta la capacidad de IAM durante el despliegue guiado. El código de Lambda usa únicamente la biblioteca estándar de Python, por lo que no necesita una etapa de compilación aparte.

Anota las salidas de la pila `WorkUrl`, `ApiId`, `ApiLogGroup`, `FunctionName` y `FunctionLogGroup`.

## Ejecutar la prueba de carga

```sh
python run_load.py --stack-name carga-progressiva-lab --region us-east-2
```

El script lee `WorkUrl` de la pila de CloudFormation indicada. k6 firma la solicitud al endpoint protegido por IAM mediante SigV4 y envía una solicitud preliminar antes de iniciar la carga. La prueba se interrumpe si la respuesta no contiene el JSON esperado.

El escenario corto incluye tres niveles estables de 2, 5 y 10 iteraciones por segundo, transiciones entre los niveles y una reducción final. Cada iteración envía una solicitud GET. La duración configurada es de 50 segundos, con un máximo de 20 usuarios virtuales. [Ejecutor con tasa de llegada creciente](https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/ramping-arrival-rate/)

### Criterios de aceptación

| Métrica | Umbral |
|---|---|
| Solicitudes HTTP fallidas durante la carga | Menos del 1% |
| Percentil 95 de la duración de las solicitudes HTTP durante la carga | Inferior a 1.000 ms |
| Verificaciones del JSON esperado | Más del 99% aprobadas |
| Iteraciones descartadas | Cero |

Las métricas HTTP de la solicitud preliminar se excluyen de los dos umbrales HTTP específicos de la carga. Una iteración descartada significa que k6 no pudo iniciar una iteración programada. Guarda el resumen final de k6 para comparar futuras ejecuciones. [Umbrales de k6](https://grafana.com/docs/k6/latest/using-k6/thresholds/)

## Observar CloudWatch

Sustituye `API_LOG_GROUP` y `FUNCTION_LOG_GROUP` por los valores devueltos por la pila.

```sh
aws logs tail "API_LOG_GROUP" --region us-east-2 --since 10m
aws logs tail "FUNCTION_LOG_GROUP" --region us-east-2 --since 10m
```

Los registros de acceso de la API contienen identificadores de solicitud, códigos de estado y campos de latencia. Lambda registra el mismo identificador de solicitud de la API, la carga nominal y su duración medida. En la consola de métricas de CloudWatch, revisa las siguientes métricas durante el intervalo de prueba. Espera unos minutos a que aparezcan las métricas.

- **API Gateway** (`AWS/ApiGateway`), filtra por ID de API y la etapa `lab`. Revisa `Count`, `4xx`, `5xx`, `Latency` e `IntegrationLatency`.
- **Lambda** (`AWS/Lambda`), filtra por nombre de función. Revisa `Invocations`, `Errors`, `Duration` y `Throttles`.

La duración registrada por k6 mide la respuesta desde la perspectiva del cliente. Las métricas de latencia y duración de AWS miden distintas partes del recorrido de la solicitud. [Métricas de APIs HTTP](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-metrics.html)

## Eliminar los recursos

Los recursos desplegados pueden generar costos. Tras recopilar los resultados, elimina la pila de prueba y los artefactos empaquetados de la aplicación mediante SAM.

```sh
sam delete --stack-name carga-progressiva-lab --region us-east-2
```

Confirma que se hayan eliminado la pila y sus dos grupos de registros. Un bucket compartido de despliegue de AWS SAM puede permanecer si se usa para otros despliegues.
