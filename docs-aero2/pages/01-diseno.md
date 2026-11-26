---
title: Diseño del sistema
layout: default
nav_order: 2
permalink: /pages/01-diseno/
---

# Diseño del sistema

El sistema objetivo es el Quanser Aero 2 en configuración de un grado de libertad:
el eje de guiñada permanece bloqueado y el controlador actúa sobre el cabeceo
`theta`.

## Objetivo de control

Hacer que `theta` siga una referencia variable con el menor error posible,
manteniendo:

- voltajes dentro de ±24 V;
- aceleraciones y velocidades dentro de límites seguros;
- transitorios controlados;
- recuperación ante perturbaciones.

## Arquitectura

```text
Referencia / perturbación
          |
          v
    Entorno Aero2Env
          |
observación -> MLP DQN -> acción discreta
          |
integrador de voltaje -> modelo lineal/no lineal
          |
      theta, theta_dot
```

## Componentes incluidos

- `aero2_env.py`: entorno Gymnasium, dinámica y recompensa.
- `aero2_trainer.py`: Double DQN implementado en NumPy.
- `aero2_policy.py`: carga e inferencia de políticas exportadas.
- `aero2_server.py`: servidor local y transmisión al navegador.
- `web/`: visualizador 3D, controles y gráficas.
- `matlab/`: scripts de integración y exportación con MATLAB.

La simulación lineal usa los parámetros nominales de la práctica. La opción
no lineal sustituye el término lineal de rigidez por `Ksp sin(theta)`.

