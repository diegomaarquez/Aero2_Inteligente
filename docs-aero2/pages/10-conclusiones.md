---
title: Conclusiones
layout: default
nav_order: 11
permalink: /pages/10-conclusiones/
---

# Conclusiones

## Estado del proyecto

El proyecto cuenta con un entorno reproducible, un entrenador DQN y políticas
exportadas que permiten revisar el comportamiento de la planta simulada. La
implementación incluye un modelo lineal y una variante no lineal; sin embargo,
una identificación experimental completa todavía debe respaldarse con datos.

## Brecha entre simulación y realidad

Las diferencias actuales pueden provenir de:

- parámetros típicos frente a parámetros identificados;
- ausencia de fricción y dinámica completa de los actuadores;
- caracterización incompleta del par-voltaje;
- perturbaciones simuladas que no representan todos los efectos reales;
- acción integrada con una configuración distinta a hardware;
- retardos de comunicación y muestreo;
- topes, cableado y holguras mecánicas.

## Síntesis

Los resultados disponibles permiten revisar la regulación en simulación y el
proceso de entrenamiento. No acreditan seguimiento de referencias variables,
identificación experimental, robustez paramétrica ni validación del agente en
hardware; esas conclusiones quedan fuera del alcance de la evidencia incluida.
