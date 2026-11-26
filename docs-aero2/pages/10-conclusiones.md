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

## Recomendaciones

- validar el entorno contra entradas idénticas en simulación y planta;
- identificar experimentalmente zona muerta, saturación y asimetría;
- incorporar el error de referencia en el estado;
- usar semillas y episodios deterministas;
- aplicar domain randomization dentro de un rango justificable;
- comparar contra PID/LQR con la misma métrica;
- completar el barrido ±2 %;
- documentar todas las pruebas físicas y errores;
- conservar pesos, CSV, código y versiones Git para trazabilidad.
