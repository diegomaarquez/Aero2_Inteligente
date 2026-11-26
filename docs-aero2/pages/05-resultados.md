---
title: Resultados de simulación
layout: default
nav_order: 6
permalink: /pages/05-resultados/
---

# Resultados de simulación

## Evidencia disponible

La siguiente figura ya está integrada en el proyecto:

![Gráfica de resultados](../assets/graficas.png)

El archivo [graficas.png](../assets/graficas.png) debe interpretarse junto con
la configuración exacta utilizada; no reemplaza las curvas exportadas de
planta real ni una tabla con semillas y condiciones iniciales.

## Entrenamientos registrados

| Política | Episodios registrados | Arquitectura | Evaluación disponible |
|:--|--:|:--|--:|
| `agent_policy.json` | 480 | 6-64-64-9 | -116.461 |
| `best_policy.json` | 160 | 6-64-64-9 | -116.461 |
| `refined_policy.json` | 3062 | 6-128-128-9 | -209.061 en último registro |
| `best_refined_policy.json` | 2070 | 6-128-128-9 | -121.054 |

La evaluación disponible se obtuvo de ocho episodios deterministas según los
metadatos de entrenamiento. Los valores negativos provienen de una penalización
acumulada y no deben compararse con otro entorno sin conservar:

- duración;
- semilla;
- recompensa;
- límites;
- condición inicial;
- versión de la política.

## Curvas pendientes

El entregable debe incluir en esta sección:

1. retorno acumulado por episodio;
2. promedio móvil de los últimos 20 episodios;
3. evaluación determinista;
4. `theta`, `theta_dot` y `u` ante cambios de referencia;
5. respuesta ante perturbaciones;
6. comparación contra PID/LQR;
7. comparación contra agente nominal bajo variación de parámetros.

La generación de tablas y gráficas reproducibles debe guardar las semillas,
el CSV crudo y el script utilizado.

