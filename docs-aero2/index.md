---
layout: default
title: Portada
nav_order: 1
---

<div class="aero-page-top">
  <span>Bitácora de ingeniería · Proyecto final</span>
  <span>Quanser / 02</span>
</div>

<section class="aero-hero" aria-labelledby="aero-title">
  <div class="aero-hero__copy">
    <p class="aero-eyebrow">Control inteligente · Equipo 1</p>
    <h1 id="aero-title">Control<br><span>en vuelo.</span></h1>
    <p class="aero-hero__lead">Diseño, entrenamiento y evaluación de un agente Double DQN para regular los dos ejes de la plataforma Quanser Aero 2.</p>
    <p class="aero-hero__team"><strong>Integrantes:</strong> Joshua Abdiel Barragan Guardado · Diego Bravo Pérez · Diego Marquez Alemán · Javier Lachica y Sanchez</p>
    <div class="aero-hero__actions">
      <a class="aero-button" href="{{ '/pages/01-diseno/' | relative_url }}">Explorar el proyecto <span aria-hidden="true">→</span></a>
      <a class="aero-text-link" href="{{ '/pages/05-resultados/' | relative_url }}">Ver resultados disponibles</a>
    </div>
  </div>
  <figure class="aero-hero__visual">
    <span class="aero-hero__index" aria-hidden="true">01</span>
    <div class="aero-hero__image-wrap">
      <img src="{{ '/assets/css/imag/Aero2_foto.png' | relative_url }}" alt="Plataforma Quanser Aero 2 con sus dos rotores" fetchpriority="high">
    </div>
    <figcaption>Plataforma de laboratorio · Quanser Aero 2</figcaption>
  </figure>
</section>

<div class="aero-project-line" aria-label="Datos del proyecto">
  <div>
    <small>Planta asignada</small>
    <strong>Aero 2 · 2 grados de libertad: cabeceo y guiñada</strong>
  </div>
  <div>
    <small>Variable de control</small>
    <strong>Ángulos θ (pitch) y ψ (yaw)</strong>
  </div>
  <div>
    <small>Objetivo</small>
    <strong>Regulación de los dos ejes; seguimiento de referencia pendiente en el agente</strong>
  </div>
</div>

<section class="aero-section" aria-labelledby="project-heading">
  <div class="aero-section-heading">
    <p class="aero-eyebrow">El reto</p>
    <h2 id="project-heading">Aprender una política que responda al movimiento real.</h2>
  </div>
  <p class="aero-section-intro">El trabajo se centra exclusivamente en la planta Aero 2 del Equipo 1. El modelo y el agente contemplan cabeceo y guiñada; el agente entrenado regula ambos ejes alrededor del equilibrio. La observación actual no incluye una referencia variable, por lo que el seguimiento de consignas aún requiere ampliar el MDP.</p>
  <div class="aero-focus-grid">
    <article class="aero-focus">
      <span class="aero-focus__number">01 / Modelo</span>
      <h3>Representar la planta</h3>
      <p>Representar los dos ejes, sus parámetros, el acoplamiento y las no linealidades de los rotores.</p>
    </article>
    <article class="aero-focus">
      <span class="aero-focus__number">02 / Agente</span>
      <h3>Formular y entrenar</h3>
      <p>Definir estados, acciones y recompensa; entrenar Double DQN y documentar sus hiperparámetros.</p>
    </article>
    <article class="aero-focus">
      <span class="aero-focus__number">03 / Evaluación</span>
      <h3>Medir el desempeño</h3>
      <p>Comparar respuestas, incluir perturbaciones y analizar variaciones paramétricas de hasta ±2 % en simulación.</p>
    </article>
  </div>
</section>

<section class="aero-roadmap" aria-labelledby="roadmap-heading">
  <div class="aero-section-heading">
    <p class="aero-eyebrow">Recorrido</p>
    <h2 id="roadmap-heading">Del modelo a la evaluación.</h2>
  </div>
  <nav class="aero-roadmap__grid" aria-label="Secciones del proyecto">
    <a class="aero-chapter" href="{{ '/pages/01-diseno/' | relative_url }}"><span class="aero-chapter__top">01 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Diseño del sistema<small>Alcance, arquitectura y seguridad</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/02-modelo/' | relative_url }}"><span class="aero-chapter__top">02 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Modelo y entorno<small>Dinámica y parámetros de referencia</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/03-mdp/' | relative_url }}"><span class="aero-chapter__top">03 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Formulación MDP<small>Estados, acciones y recompensa</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/04-entrenamiento/' | relative_url }}"><span class="aero-chapter__top">04 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Entrenamiento DQN<small>Arquitectura y proceso de aprendizaje</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/05-resultados/' | relative_url }}"><span class="aero-chapter__top">05 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Resultados<small>Evidencia y respuestas del sistema</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/06-experimental/' | relative_url }}"><span class="aero-chapter__top">06 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Pruebas experimentales<small>Transferencia y trabajo con hardware</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/07-robustez/' | relative_url }}"><span class="aero-chapter__top">07 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Robustez<small>Variaciones paramétricas ±2 %</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/08-plan/' | relative_url }}"><span class="aero-chapter__top">08 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Plan de trabajo<small>Roles y coordinación del equipo</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/11-entrega-rubrica/' | relative_url }}"><span class="aero-chapter__top">09 <span class="aero-chapter__arrow">↗</span></span><span class="aero-chapter__name">Entrega y rúbrica<small>Requisitos del repositorio y defensa</small></span></a>
  </nav>
</section>

<section class="aero-section aero-evidence" aria-labelledby="evidence-heading">
  <div>
    <p class="aero-eyebrow">Estado de la evidencia</p>
    <h2 id="evidence-heading">Resultados con trazabilidad.</h2>
    <p>Se distingue entre implementación disponible y trabajo que todavía requiere evidencia verificable. Los resultados experimentales no se presentan como completos si no están respaldados por datos.</p>
  </div>
  <table>
    <thead><tr><th>Elemento</th><th>Estado documentado</th></tr></thead>
    <tbody>
      <tr><td>Entorno de simulación y agente Double DQN</td><td>Implementado</td></tr>
      <tr><td>Políticas y registros de entrenamiento</td><td>Disponibles</td></tr>
      <tr><td>Identificación experimental del rotor</td><td>Pendiente de evidencia</td></tr>
      <tr><td>Validación del agente en planta real</td><td>Pendiente de evidencia</td></tr>
      <tr><td>Evaluación reproducible de robustez ±2 %</td><td>Pendiente de evidencia</td></tr>
    </tbody>
  </table>
</section>

<footer class="aero-footer">
  <span><strong>Control Inteligente</strong> · Proyecto final Aero 2</span>
  <span>Equipo 1 · Repositorio de documentación</span>
</footer>
