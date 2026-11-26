# Documentación Just the Docs - Aero 2

Esta carpeta contiene exclusivamente la documentación web del proyecto Aero 2.
No contiene la implementación de las demás plantas.

Para construirla:

```bash
cd docs-aero2
bundle install
bundle exec jekyll serve
```

## Publicación en GitHub Pages

El sitio se construye automáticamente desde la carpeta `docs-aero2` mediante
`.github/workflows/pages.yml`. En GitHub:

1. Abrir **Settings**.
2. Entrar en **Pages**.
3. Seleccionar **GitHub Actions** como fuente.
4. Ejecutar o esperar el workflow **Deploy Aero 2 documentation**.
