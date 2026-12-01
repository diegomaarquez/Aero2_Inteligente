---
title: Análisis de robustez
layout: default
nav_order: 8
permalink: /pages/07-robustez/
---

# Análisis de robustez

El requisito es evaluar la política nominal variando los parámetros del modelo
hasta ±2 % y describir el efecto sobre el desempeño.

## Método propuesto

Variar de forma conjunta e individual:

- `Jp`;
- `Jy`;
- `Dp`;
- `Dy`;
- `Ksp`;
- `Kpp`;
- `Kyy`;
- `Kpy` y `Kyp` cuando el acoplamiento esté activado;
- posiblemente `Vmax`;
- cualquier parámetro identificado experimentalmente.

Para cada condición:

1. conservar semilla y duración;
2. ejecutar suficientes episodios;
3. registrar error cuadrático o integral;
4. registrar sobrepico y tiempo de establecimiento;
5. registrar saturación y fallas;
6. calcular media y dispersión.

## Estado actual

No existe todavía en el repositorio un reporte verificable que cubra el barrido
completo ±2 %. Esta sección debe llenarse con resultados reproducibles antes
de afirmar robustez.

## Preguntas de análisis

- ¿cómo afecta un cambio de inercia al seguimiento?;
- ¿cuánto eleva el amortiguamiento el error?
- ¿qué ocurre con variaciones de rigidez?;
- ¿recupera el agente ante perturbaciones?;
- ¿la recompensa permite margen ante errores de modelo?;
- ¿el domain randomization mejora la transferencia?;
- ¿qué pérdida tiene respecto del controlador clásico/LQR?

