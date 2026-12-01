---
title: Modelo y entorno
layout: default
nav_order: 3
permalink: /pages/02-modelo/
---

# Modelo y entorno

## Modelo lineal de dos ejes

El modelo de la planta representa cabeceo `theta` y guiñada `psi`, con entradas
de voltaje `Vp` y `Vy`:

\[
\begin{aligned}
J_p\ddot{\theta}+D_p\dot{\theta}+K_{sp}\theta
&=D_t(K_{pp}V_p+K_{py}cV_y)+\tau_{\theta,d},\\
J_y\ddot{\psi}+D_y\dot{\psi}
&=D_t(K_{yy}V_y+K_{yp}cV_p)+\tau_{\psi,d}.
\end{aligned}
\]

El archivo `aero2_params.json` no está incluido en el repositorio. Por ello, la
configuración actual usa los valores típicos de respaldo definidos en
`aero2_params.py`; no deben presentarse como parámetros identificados de la
planta experimental.

| Parámetro | Símbolo | Valor de respaldo |
|:--|:--:|--:|
| Inercia de cabeceo | `Jp` | 0.0219 kg m² |
| Inercia de guiñada | `Jy` | 0.0220 kg m² |
| Amortiguamiento de cabeceo | `Dp` | 0.0071 N m s/rad |
| Amortiguamiento de guiñada | `Dy` | 0.0220 N m s/rad |
| Rigidez de cabeceo | `Ksp` | 0.0375 N m/rad |
| Ganancia pitch | `Kpp` | 0.0011 N m/V |
| Acoplamiento yaw a pitch | `Kpy` | 0.0021 N m/V |
| Acoplamiento pitch a yaw | `Kyp` | -0.0027 N m/V |
| Ganancia yaw | `Kyy` | 0.0022 N m/V |
| Factor de transmisión | `Dt` | 1.0 |
| Voltaje máximo | `v_max` | 24 V |
| Período de muestreo | `Ts` | 0.002 s |
| Límite de cabeceo | `theta_lim` | ±45° |
| Límite de guiñada | `psi_lim` | ±150° |
| Acoplamiento cruzado activado | `coupling` | No |

## Modelo no lineal

El entorno también permite una variante no lineal, que reemplaza el término
restaurador lineal de cabeceo por `Ksp sin(theta)`:

\[
\begin{aligned}
J_p\ddot{\theta}+D_p\dot{\theta}+K_{sp}\sin(\theta)
&=D_t(K_{pp}V_p+K_{py}cV_y)+\tau_{\theta,d},\\
J_y\ddot{\psi}+D_y\dot{\psi}
&=D_t(K_{yy}V_y+K_{yp}cV_p)+\tau_{\psi,d}.
\end{aligned}
\]

El modelo no lineal conserva la ecuación de guiñada y sustituye la rigidez
lineal de cabeceo por `Ksp sin(theta)`. La caracterización de zona muerta,
asimetría y saturación de los actuadores debe respaldarse con datos
experimentales antes de afirmar que el modelo está identificado.

El parámetro `coupling` está desactivado (`c = 0`) en la configuración por
defecto. Aunque se mantienen las ganancias cruzadas en el archivo de
parámetros, no contribuyen a la dinámica mientras este interruptor esté
apagado.

## Discretización

La clase `Aero2Env`:

1. discretiza el modelo continuo con ZOH exacto;
2. aplica una integración de Euler en los voltajes;
3. mantiene `Vp` y `Vy` dentro de ±24 V;
4. permite mantener una acción durante varios pasos de muestreo;
5. incorpora topes amortiguados durante períodos de recuperación.

El muestreo nominal es `Ts = 0.002 s`. En las políticas guardadas, la acción se
repite diez pasos y la red decide cada 20 ms.

## Identificación y validación pendientes

Para validar la planta deben añadirse al repositorio:

- condiciones de prueba;
- curvas de entrada/salida;
- método de identificación;
- comparación con parámetros identificados;
- comparación entre respuesta simulada e experimental ante la misma entrada.

