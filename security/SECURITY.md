# Política de Seguridad

## Alcance

Esta política cubre el repositorio `sis-inf/sis-inf`, que publica el perfil de la organización en GitHub. Se consideran problemas de seguridad:

- La exposición de un token, contraseña u otra credencial en el código, el historial de commits, los issues, los pull requests o los registros de GitHub Actions.
- Una vulnerabilidad en los scripts de `scripts/` o en los workflows de `.github/workflows/`, por ejemplo permisos excesivos o un uso inseguro de los secretos.
- Un cambio en `README.md` o `README.en.md` que publique datos personales o enlaces maliciosos.

Los demás proyectos de la organización tienen su propio archivo `security/SECURITY.md`.

## Reportar una vulnerabilidad

Si encuentras una vulnerabilidad o un token expuesto:

1. **No** crees un issue público ni lo menciones en un pull request o comentario.
2. Contacta en privado a los responsables del repositorio indicados en [.github/CODEOWNERS](../.github/CODEOWNERS), a través de los canales oficiales de la Carrera de Ingeniería de Sistemas e Ingeniería Informática (FNI – UTO), indicando que se trata de un reporte de seguridad de `sis-inf`:
   - **Facebook:** mensaje privado a la página [Ingeniería de Sistemas e Ingeniería Informática (@FNI.SisInf)](https://www.facebook.com/FNI.SisInf/).
   - **Teléfono:** +591 2 5276366.
   - **Presencialmente:** Ciudadela Universitaria, Facultad Nacional de Ingeniería, Oruro, Bolivia.
3. Incluye una descripción del problema, dónde lo encontraste (archivo, commit, workflow o enlace) y, si es posible, cómo reproducirlo.
4. Espera confirmación antes de divulgar.

## Tiempos de respuesta

| Etapa | Tiempo estimado |
| --- | --- |
| Confirmación de recepción | hasta 7 días |
| Evaluación inicial | hasta 14 días |
| Token expuesto | revocación lo antes posible, sin esperar a la evaluación |

Durante el análisis se informará periódicamente a quien hizo el reporte. Los detalles técnicos se publicarán solo cuando el problema esté corregido.

## Manejo de `GITHUB_TOKEN` y otras credenciales

- Los workflows usan `secrets.GITHUB_TOKEN`, que GitHub genera para cada ejecución y que deja de ser válido al terminar el trabajo. No se debe copiar su valor a ningún archivo ni imprimirlo en los registros.
- Para ejecutar los scripts en local, usa un token personal de solo lectura en una variable de entorno (`export GITHUB_TOKEN=...`), como indica [docs/guia-desarrollo.md](../docs/guia-desarrollo.md). Nunca lo escribas en el código ni en `config/perfil.json`.
- **No** commitees tokens, contraseñas ni archivos `.env`. Revisa `git diff --cached` antes de cada commit.
- Cada workflow declara solo los permisos que necesita en `permissions:`.
- Si un token se publica por error, revócalo de inmediato en **GitHub → Settings → Developer settings → Personal access tokens** y avisa a los responsables por los canales anteriores. Borrar el commit no basta: el token sigue en el historial.

## Versiones soportadas

| Versión | Soportada |
| --- | --- |
| latest | ✅ |
