---
title: Modelo y entorno
layout: default
nav_order: 3
permalink: /pages/02-modelo/
---

# Modelo y entorno

## Modelo lineal de cabeceo

La dinámica proporcionada para el proyecto es:

\[
J_p\ddot{\theta}+D_p\dot{\theta}+K_{sp}\theta
=K_p u+\tau_d
\]

Se utilizan como referencia los parámetros del documento de entrega:

| Parámetro | Símbolo | Valor nominal |
|:--|:--:|--:|
| Momento de inercia | `Jp` | 0.0219 kg m² |
| Amortiguamiento | `Dp` | 0.0071 N m s/rad |
| Rigidez | `Ksp` | 0.0375 N m/rad |
| Ganancia par-voltaje | `Kp` | 0.0011 N m/V |
| Voltaje máximo | `Vmax` | 24 V |

Los valores pueden cargarse desde `aero2_params.json`; si no existe el archivo,
el programa usa valores típicos definidos en `Aero2Params`.

## Modelo no lineal

El entorno incorpora una variante no lineal:

\[
J_p\ddot{\theta}+D_p\dot{\theta}+K_{sp}\sin(\theta)
=\tau_r(u)+\tau_d
\]

Esta característica representa el par restaurador debido al desplazamiento del
centro de masa. La caracterización de zona muerta, asimetría y saturación
`tau_r(u)` debe realizarse y respaldarse con datos experimentales antes de
afirmar que el modelo está identificado.

## Discretización

La clase `Aero2Env`:

1. discretiza el modelo continuo con ZOH exacto;
2. aplica una integración de Euler en los voltajes;
3. mantiene `Vp` y `Vy` dentro de ±24 V;
4. permite mantener una acción durante varios pasos de muestreo;
5. incorpora topes amortiguados durante períodos de recuperación.

El muestreo nominal es `Ts = 0.002 s`. Una decisión se puede repetir diez veces
por configuración actual, por lo que la aplicación efectiva es cada 20 ms.

## Identificación y validación pendientes

Para cumplir el entregable deben añadirse al repositorio:

- condiciones de prueba;
- curvas de entrada/salida;
- método de identificación;
- comparación con parámetros nominales;
- comparación entre respuesta simulada e experimental ante la misma entrada.

