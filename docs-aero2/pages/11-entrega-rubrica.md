---
title: Entrega y rúbrica
layout: default
nav_order: 12
permalink: /pages/11-entrega-rubrica/
---

# Entrega y rúbrica

## Entregables Aero 2

El repositorio debe contener:

1. diseño y validación del modelo no lineal o gemelo digital;
2. identificación de parámetros y característica par-voltaje;
3. formulación del MDP;
4. arquitectura y proceso de entrenamiento DQN;
5. pesos de las redes;
6. código de entrenamiento e implementación;
7. curvas de aprendizaje;
8. respuestas temporales ante referencias y perturbaciones;
9. resultados reales y simulados;
10. análisis de robustez con variaciones nominales de ±2 %;
11. comparación con PID o LQR;
12. plan de trabajo y cronograma;
13. evidencia del historial del repositorio;
14. conclusiones sobre simulación-realidad.

## Modelado y validación

Para el modelo no lineal deben registrarse:

- zona muerta;
- asimetría entre sentidos;
- saturación;
- fricción o amortiguamiento;
- rigidez restauradora;
- parámetros nominales e identificados;
- comparación con el modelo real ante la misma entrada.

## Presentación experimental

Cada prueba deberá documentar condiciones iniciales, referencia, perturbación,
voltaje, ángulos, fecha, unidad utilizada y política empleada.

Las pruebas en planta deben mantener:

- saturación de acciones;
- límite automático de ángulos;
- nivel inicial seguro;
- acceso al paro de emergencia.

## Rúbrica

El proyecto se evalúa en siete criterios:

| Criterio | Evidencia esperada |
|:--|:--|
| Implementación técnica | agente funcional y transferencia coherente |
| MDP e hiperparámetros | formulación justificada y aprendizaje estable |
| Análisis de resultados | curvas, tablas y comparación con referencia |
| Discusión argumentada | relación entre teoría, práctica y objetivos |
| Comunicación y repositorio | formato profesional y trazabilidad |
| Defensa oral | dominio técnico y respuestas claras |
| Trabajo en equipo | roles, integración e historial Git |

## Sustentación oral

Todos los integrantes deben participar y estar preparados para explicar
cualquier parte del proyecto. La defensa debe demostrar:

- comprensión del modelo;
- elección del estado y recompensa;
- funcionamiento de DQN;
- interpretación de curvas;
- causas de divergencias simulación-realidad;
- seguridad y robustez;
- contribución individual integrada al trabajo del equipo.
