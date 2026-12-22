[English](README.md) · [Português](README.pt-BR.md) · **Español**

# Pruebas de carga progresiva en AWS

Laboratorio para observar cómo se comporta una API HTTP a medida que aumenta el tráfico. Grafana k6 genera las solicitudes, Amazon API Gateway las dirige a AWS Lambda y Amazon CloudWatch proporciona registros y métricas. La infraestructura está definida con AWS SAM.

La API usa autorización de IAM. La prueba aumenta la tasa de llegada a 2, 5 y 10 solicitudes por segundo durante 50 segundos y evalúa la latencia, la tasa de errores y las respuestas válidas. Estos son los parámetros y criterios de aceptación. Los resultados medidos en AWS dependerán del entorno desplegado.

[Guía de arquitectura, despliegue, pruebas de carga y eliminación](aws-lab/README.es.md)

## Ejercicios originales

Los tres scripts de k6 de la raíz son los ejercicios originales con tasas de llegada constantes de 10, 50 y 100 iteraciones por segundo. Usan un endpoint público de demostración y se conservan como referencias de estudio. Ejecuta el nuevo laboratorio contra tu propia pila de AWS siguiendo la guía anterior.
