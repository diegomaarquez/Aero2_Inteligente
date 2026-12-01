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
registros de entrenamiento, además de gráficas y video de pruebas realizadas
en la planta física Aero 2.

## Límites de la evidencia

Las gráficas no incluyen referencias ni todas las unidades necesarias para
calcular métricas de seguimiento. Tampoco se incluyen identificación
experimental de parámetros ni un análisis reproducible de robustez ±2 %.
Las políticas documentadas regulan alrededor del equilibrio y no siguen
referencias variables.

El agente se probó en el Aero 2 real, como muestran el video y las gráficas.
Los archivos disponibles no relacionan esa prueba con un checkpoint concreto.
Además, los parámetros usados por el simulador son valores típicos de respaldo
y no una identificación de la planta experimental.
