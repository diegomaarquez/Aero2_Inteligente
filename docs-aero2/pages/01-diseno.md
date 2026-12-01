---
title: Diseño y modelo
layout: default
nav_order: 2
permalink: /pages/01-diseno/
---

# Diseño y modelo

El proyecto modela el Quanser Aero 2 con **dos grados de libertad**: cabeceo
`theta` y guiñada `psi`. El entorno y el agente representan ambos ejes, con
acciones de voltaje para los dos rotores.

## Control y arquitectura

La política entrenada regula ambos ángulos alrededor del equilibrio. El estado
implementado no incluye una referencia variable, por lo que no realiza
seguimiento de consignas.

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

## Modelo lineal

El modelo representa cabeceo y guiñada con voltajes de entrada `Vp` y `Vy`:

$$
\begin{aligned}
J_p\ddot{\theta}+D_p\dot{\theta}+K_{sp}\theta
&=D_t(K_{pp}V_p+K_{py}cV_y)+\tau_{\theta,d},\\
J_y\ddot{\psi}+D_y\dot{\psi}
&=D_t(K_{yy}V_y+K_{yp}cV_p)+\tau_{\psi,d}.
\end{aligned}
$$

El entorno permite sustituir la rigidez lineal de cabeceo por `Ksp sin(theta)`.
El acoplamiento cruzado está desactivado por defecto (`c = 0`).

## Parámetros y simulación

No se incluye `aero2_params.json`; la simulación usa los valores típicos de
respaldo de `aero2_params.py`, no parámetros identificados experimentalmente.

| Parámetro | Símbolo | Valor de respaldo |
|:--|:--:|--:|
| Inercia de cabeceo / guiñada | `Jp` / `Jy` | 0.0219 / 0.0220 kg m² |
| Amortiguamiento de cabeceo / guiñada | `Dp` / `Dy` | 0.0071 / 0.0220 N m s/rad |
| Rigidez de cabeceo | `Ksp` | 0.0375 N m/rad |
| Ganancias de voltaje | `Kpp`, `Kpy`, `Kyp`, `Kyy` | 0.0011, 0.0021, -0.0027, 0.0022 N m/V |
| Voltaje máximo | `v_max` | 24 V |
| Período de muestreo | `Ts` | 0.002 s |
| Límites angulares | `theta_lim`, `psi_lim` | ±45°, ±150° |

El entorno discretiza la dinámica con ZOH exacto, integra los voltajes mediante
Euler y los limita a ±24 V. Las políticas mantienen cada acción durante diez
pasos, de modo que la red decide cada 20 ms. Los topes durante recuperación
son parte del simulador, no una validación de seguridad del hardware.

## Componentes

- `aero2_env.py`: entorno Gymnasium, dinámica y recompensa.
- `aero2_trainer.py`: Double DQN implementado en NumPy.
- `aero2_policy.py`: carga e inferencia de políticas exportadas.
- `aero2_server.py`: servidor local y transmisión al navegador.
- `web/`: visualizador 3D, controles y gráficas.
- `matlab/`: scripts de integración y exportación con MATLAB.

