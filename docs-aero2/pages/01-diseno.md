---
title: Diseño del sistema
layout: default
nav_order: 2
permalink: /pages/01-diseno/
---

# Diseño del sistema

El proyecto modela el Quanser Aero 2 con **dos grados de libertad**: cabeceo
`theta` y guiñada `psi`. El entorno y el agente representan ambos ejes, con
acciones de voltaje para los dos rotores.

## Objetivo de control

La política entrenada actualmente regula ambos ángulos alrededor del equilibrio.
El estado implementado no incluye una referencia variable; por eso, el
seguimiento de consignas de cabeceo es un objetivo pendiente de incorporar al
MDP. En ambos ejes se deben mantener:

- voltajes dentro de ±24 V;
- aceleraciones y velocidades dentro de límites seguros;
- transitorios controlados;
- recuperación ante perturbaciones.

## Arquitectura

```text
Estado actual / perturbación
          |
          v
    Entorno Aero2Env
          |
observación [theta, psi, dtheta, dpsi, Vp, Vy] -> MLP Double DQN -> acción discreta
          |
integrador de voltaje -> modelo lineal/no lineal
          |
      theta, psi, theta_dot, psi_dot
```

## Componentes incluidos

- `aero2_env.py`: entorno Gymnasium, dinámica y recompensa.
- `aero2_trainer.py`: Double DQN implementado en NumPy.
- `aero2_policy.py`: carga e inferencia de políticas exportadas.
- `aero2_server.py`: servidor local y transmisión al navegador.
- `web/`: visualizador 3D, controles y gráficas.
- `matlab/`: scripts de integración y exportación con MATLAB.

La simulación usa los valores típicos de respaldo de `aero2_params.py`. La
opción no lineal sustituye el término lineal de rigidez por `Ksp sin(theta)`.

