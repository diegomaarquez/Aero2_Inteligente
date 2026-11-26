---
title: Implementación experimental
layout: default
nav_order: 7
permalink: /pages/06-experimental/
---

# Implementación experimental

Esta página documenta los requisitos para transferir la política al hardware.
No debe marcarse como completada hasta contar con registros experimentales.

## Requisitos previos

- verificar límites mecánicos y eléctricos;
- verificar cableado y topes;
- confirmar sentido positivo de cabeceo;
- establecer límites de ángulo;
- configurar paro automático;
- mantener acceso al paro de emergencia;
- iniciar con el menor voltaje seguro posible.

## Identificación

Para caracterizar la planta real deben obtenerse datos que permitan estimar:

- momento de inercia;
- amortiguamiento;
- rigidez;
- ganancia par-voltaje;
- zona muerta;
- asimetría entre sentidos;
- saturación;
- retardos y acoples.

Los datos y el método deben compararse con los valores nominales de la práctica.

## Transferencia

La transferencia puede realizarse mediante QUARC o API de Python de Quanser.
Antes de la prueba final debe comprobarse que:

1. el JSON utilizado corresponde a la acción/observación registrada;
2. la acción está saturada;
3. los estados están en unidades físicas consistentes;
4. el modelo usa el mismo período de muestreo;
5. existe condición de paro por límites;
6. una persona tiene acceso inmediato al paro de emergencia.

## Evidencia requerida

Incluir, por prueba:

- fecha y unidad utilizada;
- versión de código y política;
- condiciones iniciales;
- referencias;
- perturbaciones;
- voltajes aplicados;
- curva temporal;
- eventos y fallas;
- video corto si está autorizado.

