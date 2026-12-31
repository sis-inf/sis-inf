# Changelog

<!-- markdownlint-disable MD024 -- Keep a Changelog repite encabezados como Added en cada versión. -->

Todos los cambios importantes de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el versionado semántico.

## [Unreleased]

### Added
- Sin cambios registrados todavía.

## [0.1.0] - 2026-11-13

### Added
- Orquestador `scripts/actualizar_perfil.py` para automatizar la actualización del perfil institucional a partir de `config/perfil.json`.
- Generación y actualización de las secciones automáticas de cifras, proyectos, lenguajes, colaboradores y primeras issues.
- Soporte para actualizar los README en español (`README.md`) e inglés (`README.en.md`).
- Script CLI para validar los marcadores de los README.
- Pruebas automatizadas para consultas a GitHub, aportes, repositorios, lenguajes, secciones generadas y marcadores del README.
- Documentación de desarrollo, pruebas, arquitectura de scripts, automatización y CI.

### Changed
- Organización de la configuración del perfil institucional y de los repositorios incluidos en la actualización automática.
- Sincronización del contenido y los encabezados de las secciones de los README bilingües.
- Actualización periódica de los datos del perfil institucional.

### Fixed
- Manejo de errores y tiempos de espera en las consultas a la API de GitHub.
- Correcciones en la codificación de URL y en la generación de enlaces.
- Ajustes en la representación de lenguajes con porcentajes pequeños y de listas vacías.
- Correcciones en los marcadores y bloques automáticos de los README.
