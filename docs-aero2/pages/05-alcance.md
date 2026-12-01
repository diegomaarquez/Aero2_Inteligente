---
title: Alcance y conclusiones
layout: default
nav_order: 6
permalink: /pages/05-alcance/
---

# Alcance y conclusiones

## Qué está implementado

El proyecto incluye un entorno de simulación de dos ejes, variantes lineal y
no lineal del modelo, un entrenador Double DQN y políticas exportadas. Hay
registros de entrenamiento, gráficas de simulación y un video de la planta.

## Límites de la evidencia

Las gráficas de resultados no incluyen referencias ni todas las unidades
necesarias para calcular métricas de seguimiento. El video no acredita una
prueba del agente DQN en hardware. Tampoco se incluyen identificación
experimental de parámetros ni un análisis reproducible de robustez ±2 %.
Además, las políticas regulan alrededor del equilibrio y no siguen referencias
variables.

Por tanto, los resultados sustentan el entrenamiento y la regulación en
simulación, pero no una transferencia validada al equipo físico. Los parámetros
usados son valores típicos de respaldo y pueden diferir de la planta real.
