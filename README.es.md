[English](README.md) · [Português](README.pt-BR.md) · **Español**

# Pruebas de carga progresiva en AWS

[![Validación del laboratorio de AWS](https://github.com/guimotta11/carga-progressiva/actions/workflows/aws-lab.yml/badge.svg?event=pull_request)](https://github.com/guimotta11/carga-progressiva/actions/workflows/aws-lab.yml)

Laboratorio para observar cómo se comporta una API HTTP a medida que aumenta el tráfico. Grafana k6 genera las solicitudes, Amazon API Gateway las dirige a AWS Lambda y Amazon CloudWatch proporciona registros y métricas. La infraestructura está definida con AWS SAM.

La API usa autorización de IAM. La prueba aumenta la tasa de llegada a 2, 5 y 10 solicitudes por segundo durante 50 segundos y evalúa la latencia, la tasa de errores y las respuestas válidas. Los criterios de aceptación se describen en la guía. Los resultados de la primera ejecución en AWS se muestran a continuación.

[Guía de arquitectura, despliegue, pruebas de carga y eliminación](aws-lab/README.es.md)

## Resultados de las pruebas en AWS

La prueba se ejecutó el 22 de diciembre de 2026 (UTC), en la región `us-east-2`, con el commit `86e8690`. El escenario progresivo de 50 segundos cumplió los cuatro criterios de aceptación de k6.

### k6

| Métrica de k6 | Resultado |
|---|---:|
| Solicitudes HTTP | 258 (incluida una solicitud preliminar) |
| Iteraciones de carga | 257 |
| Verificaciones de respuestas válidas | 257/257 (100%) |
| Solicitudes HTTP fallidas durante la carga | 0% |
| Duración media de las solicitudes HTTP durante la carga | 234,54 ms |
| Duración p95 de las solicitudes HTTP durante la carga | 267,17 ms |
| Iteraciones descartadas | 0 |

### CloudWatch

| Métrica de CloudWatch | Resultado |
|---|---:|
| Solicitudes en API Gateway | 258 |
| Errores 4xx / 5xx de API Gateway | 0 / 0 |
| Latencia p95 de API Gateway | 85,20 ms |
| Latencia de integración p95 | 69,55 ms |
| Invocaciones de Lambda | 258 |
| Errores / limitaciones de Lambda | 0 / 0 |
| Duración media de Lambda | 52,20 ms |
| Duración p95 de Lambda | 54,63 ms |

CloudWatch registró HTTP 200 en las 258 solicitudes y confirmó la coincidencia de los 258 identificadores de solicitud entre los registros de API Gateway y los de Lambda. La pila y el bucket de despliegue se eliminaron después de recopilar los resultados. [Registro completo de la validación en el PR #1](https://github.com/guimotta11/carga-progressiva/pull/1)

## Ejercicios originales

Los tres scripts de k6 de la raíz son los ejercicios originales con tasas de llegada constantes de 10, 50 y 100 iteraciones por segundo. Usan un endpoint público de demostración y se conservan como referencias de estudio. Ejecuta el nuevo laboratorio contra tu propia pila de AWS siguiendo la guía anterior.
