# Gobernanza de la organización sis-inf

## 1. Propósito y alcance

Este documento define cómo se organiza la comunidad de `sis-inf`: qué roles existen, cómo se incorpora un nuevo proyecto estudiantil a la organización, qué estándares mínimos debe cumplir mientras está activo y cuándo se archiva.

Se aplica a todos los repositorios de la organización `sis-inf` en GitHub.

Este documento complementa [CONTRIBUTING.md](CONTRIBUTING.md), que describe el flujo de trabajo con issues, ramas, commits y pull requests, y el archivo [.github/CODEOWNERS](.github/CODEOWNERS), que indica quiénes revisan cada parte de este repositorio.

## 2. Roles y responsabilidades

Los roles describen responsabilidades; no conceden permisos por sí mismos. Los permisos efectivos son los configurados en GitHub por los administradores de la organización.

### Estudiantes contribuidores

- Eligen una issue, solicitan su asignación y esperan a que se la asignen antes de comenzar, como indica [CONTRIBUTING.md](CONTRIBUTING.md).
- Trabajan en una rama propia creada desde `dev` y abren el pull request contra `dev`, con la línea `Closes #N`.
- Modifican únicamente los archivos indicados en la issue.
- Atienden las observaciones de revisión y no integran sus propios cambios.

### Revisores

- Revisan que el pull request corresponda a la issue asociada, se dirija a `dev` y no incluya cambios fuera de su alcance.
- Comprueban que la integración continua (CI) esté en verde y que no haya conflictos con la rama de destino.

### Docentes mantenedores

- Definen las issues de cada proyecto, con su contexto, archivos a tocar, rama de trabajo y criterios de aceptación.
- Asignan las issues y priorizan el trabajo.
- Aprueban e integran los pull requests. En este repositorio, la aprobación de los responsables indicados en [.github/CODEOWNERS](.github/CODEOWNERS) es obligatoria; `config/` y `.github/workflows/` tienen un responsable específico.
- Deciden la incorporación y el archivado de proyectos (secciones 3 y 5).

## 3. Ciclo de vida de un proyecto

Cada proyecto de la organización pasa por estas etapas:

| Etapa | Descripción |
| --- | --- |
| Propuesta | Se plantea la idea del proyecto en una issue de este repositorio. |
| Incubación | El proyecto se crea a partir de la plantilla `proyecto-base` y se preparan los estándares mínimos (sección 4). |
| Activo | El proyecto recibe issues y pull requests de forma regular. |
| Archivado | El proyecto deja de recibir cambios y queda disponible solo para lectura (sección 5). |

### Criterios para incorporar un nuevo proyecto

Un proyecto se incorpora a la organización cuando:

1. Existe una issue en este repositorio que describe su objetivo, el problema que resuelve para la carrera y el lenguaje o tecnología principal.
2. Cuenta con al menos un docente mantenedor que se hace responsable de su revisión.
3. Los docentes mantenedores aprueban la propuesta en esa issue.
4. El repositorio se crea a partir de [proyecto-base](https://github.com/sis-inf/proyecto-base) y cumple los estándares mínimos de la sección 4 antes de recibir contribuciones.

## 4. Estándares mínimos de calidad

Todo proyecto activo de la organización debe contar con:

- **Licencia abierta:** un archivo `LICENSE` con una licencia de software libre, por ejemplo MIT o GPL-3.0, las que usan los proyectos actuales.
- **README:** un `README.md` que explique qué hace el proyecto, cómo instalarlo o ejecutarlo y cómo contribuir.
- **CI:** al menos un workflow en `.github/workflows/` que se ejecute en cada pull request.
- **Ramas:** `main` como rama estable y `dev` como rama de desarrollo. Los cambios entran a `dev` mediante pull requests y nunca con `push` directo a `main`.

## 5. Política de archivado

Un proyecto puede archivarse cuando no recibe commits ni pull requests integrados durante dos semestres académicos seguidos.

Antes de archivarlo, los docentes mantenedores lo anuncian en una issue de este repositorio y esperan al menos 30 días por si alguien se ofrece a mantenerlo. Al archivarlo, se indica en su `README.md` el motivo.
