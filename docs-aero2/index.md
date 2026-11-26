---
title: Inicio
layout: default
nav_order: 1
---

# Control inteligente del Quanser Aero 2

Este repositorio documenta el diseño, simulación y entrenamiento de un agente
Deep Q-Network (DQN) para el seguimiento de la posición angular de cabeceo
`theta` del Quanser Aero 2, con el eje de guiñada bloqueado.

## Alcance de esta entrega

- Control de cabeceo en simulación.
- Entorno lineal y entorno no lineal incluido en el código.
- Entrenamiento DQN con memoria de repetición y red objetivo.
- Visualización 3D y transmisión en tiempo casi real.
- Documentación separada para el Aero 2.

## Estado verificable

| Elemento | Estado |
|:--|:--|
| Entorno Gymnasium | Implementado |
| Entrenamiento Double DQN | Implementado |
| Pesos entrenados | Incluidos |
| Visualizador web | Implementado |
| Validación con planta real | Pendiente de registro |
| Identificación experimental del par-voltaje | Pendiente de registro |
| Barrido de robustez ±2 % | Pendiente de ejecución y registro |

Las afirmaciones experimentales no se presentan como realizadas si todavía no
existe evidencia en el repositorio.

## Navegación

- [Diseño del sistema](pages/01-diseno/)
- [Modelo y entorno](pages/02-modelo/)
- [Formulación del MDP](pages/03-mdp/)
- [Entrenamiento del agente](pages/04-entrenamiento/)
- [Resultados de simulación](pages/05-resultados/)
- [Implementación experimental](pages/06-experimental/)
- [Análisis de robustez](pages/07-robustez/)
- [Plan de trabajo](pages/08-plan/)
- [Ejecución del proyecto](pages/09-ejecucion/)
- [Conclusiones](pages/10-conclusiones/)
- [Rúbrica y requisitos](pages/11-entrega-rubrica/)

