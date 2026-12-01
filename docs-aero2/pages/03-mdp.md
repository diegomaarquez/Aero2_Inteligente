---
title: Formulación del MDP
layout: default
nav_order: 4
permalink: /pages/03-mdp/
---

# Formulación del MDP

## Estado

Un estado apropiado para seguimiento de referencia podría ser:

\[
s_k=[e_k,\dot{\theta}_k,\theta_{ref,k}]^T,\qquad
e_k=\theta_{ref,k}-\theta_k
\]

El estado puede ampliarse con el error integral o con el voltaje anterior,
según la estrategia elegida.

Las políticas incluidas en el repositorio usan seis entradas:

\[
s_k=[\theta_k,\psi_k,\dot{\theta}_k,\dot{\psi}_k,V_{p,k}/24,V_{y,k}/24]^T
\]

Los ángulos y velocidades están en radianes y radianes por segundo; los
voltajes se dividen por el límite de 24 V. Las velocidades se obtienen mediante
un filtro de derivada con `tau_filt = 0.02 s`. Puede desactivarse
`obs_voltage` para usar cuatro entradas, pero esa forma es incompatible con las
redes guardadas. El estado actual no incluye `theta_ref` ni el error de
seguimiento: las políticas incluidas fueron entrenadas para regulación, no
para seguir una referencia variable.

## Acciones

El conjunto discreto contiene nueve incrementos de voltaje:

\[
\Delta u \in
\{-1.5,0,1.5\}\times\{-1.5,0,1.5\}
\]

Los incrementos se integran y se saturan a ±24 V. Las políticas guardadas usan
`integrator_gain = 10` y `action_repeat = 10`; con `Ts = 0.002 s`, cada decisión
se mantiene durante 20 ms.

## Recompensa

La recompensa implementada penaliza posición, velocidad y esfuerzo:

\[
r_k=
-\left[
2(\theta_k^2+\psi_k^2)
+0.1(\dot{\theta}_k^2+\dot{\psi}_k^2)
+0.001(V_{p,k}^2+V_{y,k}^2)
\right]
\]

Una salida fuera de los límites se castiga con `-500`. Esta formulación regula
ambos ángulos hacia cero; no incorpora explícitamente seguimiento de una
referencia variable.

## Condiciones de término

- límite absoluto de cabeceo;
- límite absoluto de guiñada;
- máximo de pasos del episodio;
- período adicional de recuperación después de una perturbación.

## Decisiones que requieren validación

- empleo de referencia en el estado;
- inclusión del error integral;
- discretización fina o gruesa de voltajes;
- cambios de recompensa;
- uso de un modelo lineal frente al no lineal.

