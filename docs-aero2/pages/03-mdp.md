---
title: Formulación del MDP
layout: default
nav_order: 4
permalink: /pages/03-mdp/
---

# Formulación del MDP

## Estado

La formulación requerida por el proyecto para seguimiento de referencia es:

\[
s_k=[e_k,\dot{\theta}_k,\theta_{ref,k}]^T,\qquad
e_k=\theta_{ref,k}-\theta_k
\]

El estado puede ampliarse con el error integral o con el voltaje anterior,
según la estrategia elegida.

La implementación actual observa seis variables normalizadas:

\[
s_k=[\theta_k,\psi_k,\dot{\theta}_k,\dot{\psi}_k,V_{p,k}/24,V_{y,k}/24]^T
\]

Puede desactivarse `obs_voltage` para comparar una observación de cuatro
variables. La forma de cuatro entradas no contiene el estado de los integradores
de voltaje y es incompatible con las redes entrenadas que sí lo contienen.
Esta implementación todavía no incluye `theta_ref` ni el error en el estado,
por lo que debe modificarse antes de presentar seguimiento de referencia.

## Acciones

El conjunto discreto contiene nueve incrementos de voltaje:

\[
\Delta u \in
\{-1.5,0,1.5\}\times\{-1.5,0,1.5\}
\]

Los incrementos se integran y se saturan a ±24 V. Esta forma mantiene una acción
relativamente suave, pero introduce una dinámica adicional que debe considerarse
en el diseño y el ajuste.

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

Una salida fuera de los límites se castiga con `-500`. Esta formulación busca
regular el cabeceo, aunque no incluye explícitamente una referencia variable:
el entorno configurado documenta seguimiento de pitch, por lo que la referencia
debe incorporarse al estado o reducirse mediante error `theta_ref-theta`.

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

