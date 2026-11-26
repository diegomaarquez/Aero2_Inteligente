---
layout: default
title: Portada
nav_order: 1
---

<section class="aero-hero" aria-labelledby="aero-title">
  <div class="aero-hero__copy">
    <p class="aero-kicker">PROYECTO FINAL · CONTROL INTELIGENTE</p>
    <h1 id="aero-title">Quanser<br><span>Aero 2</span></h1>
    <p class="aero-hero__lead">Diseño e implementación de un agente Deep Q-Network para controlar el cabeceo de una plataforma altamente no lineal.</p>
    <dl class="aero-meta">
      <div>
        <dt>Asignatura</dt>
        <dd>Control Inteligente</dd>
      </div>
      <div>
        <dt>Docentes</dt>
        <dd>Dr. Alexandro López González<br>Dr. Julio Antonio Caballero Mora</dd>
      </div>
      <div>
        <dt>Planta</dt>
        <dd>Quanser Aero 2 · 1 grado de libertad</dd>
      </div>
    </dl>
  </div>
  <figure class="aero-hero__figure">
    <img src="{{ '/assets/css/imag/Aero2_foto.png' | relative_url }}" alt="Plataforma Quanser Aero 2" fetchpriority="high">
    <figcaption>Quanser Aero 2 · Plataforma de cabeceo y guiñada</figcaption>
  </figure>
</section>

<section class="aero-intro" aria-labelledby="project-overview">
  <p class="aero-kicker">DESCRIPCIÓN DEL PROYECTO</p>
  <h2 id="project-overview">Aprendizaje por refuerzo para control angular</h2>
  <p>El equipo desarrolla y valida un entorno no lineal, formula el proceso de decisión de Markov, diseña y entrena un DQN, compara su desempeño con control clásico y analiza su transferencia a la planta real ante referencias y perturbaciones.</p>
</section>

<section class="aero-status" aria-labelledby="status-heading">
  <div class="aero-section-heading">
    <div>
      <p class="aero-kicker">OBJETIVOS</p>
      <h2 id="status-heading">Objetivos de la entrega</h2>
    </div>
    <p>Modelado · MDP · DQN · Validación · Robustez</p>
  </div>
  <ul>
    <li>Identificar y validar el modelo no lineal, la zona muerta, la asimetría y la saturación del empuje.</li>
    <li>Definir estados, acciones, recompensa y condiciones de término.</li>
    <li>Entrenar y transferir el agente a la planta con límites y protecciones.</li>
    <li>Evaluar referencias, perturbaciones y variaciones paramétricas de hasta ±2 %.</li>
  </ul>
</section>

<section class="aero-status" aria-labelledby="status-verifiable">
  <div class="aero-section-heading">
    <div>
      <p class="aero-kicker">ESTADO ACTUAL</p>
      <h2 id="status-verifiable">Evidencia del repositorio</h2>
    </div>
  </div>
  <table>
    <thead><tr><th>Elemento</th><th>Estado</th></tr></thead>
    <tbody>
      <tr><td>Entorno Gymnasium lineal/no lineal</td><td>Implementado</td></tr>
      <tr><td>Double DQN y pesos exportados</td><td>Implementado</td></tr>
      <tr><td>Visualizador y servidor local</td><td>Implementado</td></tr>
      <tr><td>Identificación experimental completa</td><td>Pendiente de evidencia</td></tr>
      <tr><td>Pruebas en planta real</td><td>Pendiente de evidencia</td></tr>
      <tr><td>Barrido reproducible de robustez ±2 %</td><td>Pendiente de evidencia</td></tr>
    </tbody>
  </table>
</section>

<section class="aero-chapters" aria-labelledby="chapter-heading">
  <div class="aero-section-heading">
    <div>
      <p class="aero-kicker">RECORRIDO</p>
      <h2 id="chapter-heading">Contenido del proyecto</h2>
    </div>
  </div>
  <div class="aero-chapter-grid">
    <a class="aero-chapter" href="{{ '/pages/01-diseno/' | relative_url }}"><span class="aero-chapter__number">01</span><span class="aero-chapter__text"><strong>Diseño del sistema</strong><small>Arquitectura y seguridad</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/02-modelo/' | relative_url }}"><span class="aero-chapter__number">02</span><span class="aero-chapter__text"><strong>Modelo y entorno</strong><small>Lineal, no lineal y validación</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/03-mdp/' | relative_url }}"><span class="aero-chapter__number">03</span><span class="aero-chapter__text"><strong>Formulación MDP</strong><small>Estados, acciones y recompensa</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/04-entrenamiento/' | relative_url }}"><span class="aero-chapter__number">04</span><span class="aero-chapter__text"><strong>Entrenamiento DQN</strong><small>Arquitectura e hiperparámetros</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/05-resultados/' | relative_url }}"><span class="aero-chapter__number">05</span><span class="aero-chapter__text"><strong>Resultados</strong><small>Aprendizaje y respuestas temporales</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/06-experimental/' | relative_url }}"><span class="aero-chapter__number">06</span><span class="aero-chapter__text"><strong>Implementación</strong><small>Transferencia y pruebas reales</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/07-robustez/' | relative_url }}"><span class="aero-chapter__number">07</span><span class="aero-chapter__text"><strong>Robustez</strong><small>Variaciones paramétricas ±2 %</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/08-plan/' | relative_url }}"><span class="aero-chapter__number">08</span><span class="aero-chapter__text"><strong>Plan de trabajo</strong><small>Roles y cronograma</small></span></a>
    <a class="aero-chapter" href="{{ '/pages/11-entrega-rubrica/' | relative_url }}"><span class="aero-chapter__number">09</span><span class="aero-chapter__text"><strong>Entrega y rúbrica</strong><small>Requisitos y defensa</small></span></a>
  </div>
</section>

