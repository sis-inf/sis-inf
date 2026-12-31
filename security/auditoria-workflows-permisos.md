# Auditoría de permisos y seguridad de GitHub Actions

## 1. Objetivo y alcance

Este documento revisa los cuatro workflows de `.github/workflows/` para identificar sus permisos actuales, el uso de acciones de terceros y posibles riesgos de inyección de comandos.

Archivos revisados:

- `actualizar-perfil.yml`
- `enlaces.yml`
- `markdown-lint.yml`
- `pruebas.yml`

La revisión se realizó sobre los archivos de la rama `dev`.

## 2. Resumen de permisos actuales

| Workflow | Permiso actual | Necesidad funcional | Recomendación |
| --- | --- | --- | --- |
| `actualizar-perfil.yml` | `contents: write` | Actualiza los README y realiza un push a `main`. | Mantener escritura únicamente en el job que realiza la actualización. |
| `enlaces.yml` | `contents: read` | Lee los archivos Markdown para comprobar enlaces. | Mantener solo lectura. |
| `markdown-lint.yml` | `contents: read` | Lee los archivos Markdown para ejecutar el análisis. | Mantener solo lectura. |
| `pruebas.yml` | `contents: read` | Descarga el código para ejecutar las pruebas. | Mantener solo lectura. |

### 2.1. Análisis de permisos

El workflow `actualizar-perfil.yml` requiere `contents: write` porque genera cambios en los README y los envía a la rama `main`.

Los otros tres workflows no necesitan modificar el repositorio. Por tanto, `contents: read` es suficiente para sus tareas actuales.

Se recomienda declarar los permisos mínimos necesarios a nivel de job cuando sea posible, evitando conceder permisos de escritura a trabajos que no los necesitan.

Para los workflows de lectura, se recomienda mantener explícitamente:

```yaml
permissions:
  contents: read
```

Para el job de actualización:

```yaml
permissions:
  contents: write
```

La escritura debe permanecer limitada al job que necesita realizar el commit y el push.

## 3. Auditoría del pinneado de GitHub Actions

Se identificaron dos formas de referenciar acciones:

- **SHA completo:** identifica una versión inmutable de la acción.
- **Etiqueta de versión (`@vN`):** es más sencilla de mantener, pero puede cambiar con el tiempo.

| Workflow | Acción | Referencia actual | Evaluación |
| --- | --- | --- | --- |
| `actualizar-perfil.yml` | `actions/checkout` | SHA completo | Correcto |
| `actualizar-perfil.yml` | `actions/setup-python` | SHA completo | Correcto |
| `enlaces.yml` | `actions/checkout` | `@v7` | Recomendable fijar SHA |
| `enlaces.yml` | `lycheeverse/lychee-action` | `@v2` | Recomendable fijar SHA |
| `markdown-lint.yml` | `actions/checkout` | `@v7` | Recomendable fijar SHA |
| `markdown-lint.yml` | `DavidAnson/markdownlint-cli2-action` | `@v24` | Recomendable fijar SHA |
| `pruebas.yml` | `actions/checkout` | `@v7` | Recomendable fijar SHA |
| `pruebas.yml` | `actions/setup-python` | `@v7` | Recomendable fijar SHA |

### 3.1. Recomendaciones para el pinneado

Se recomienda fijar todas las acciones de terceros mediante el SHA completo del commit correspondiente.

Ejemplo de referencia:

```yaml
uses: actions/checkout@<SHA_COMPLETO> # vX.Y.Z
```

Antes de actualizar una referencia, se debe comprobar que el SHA corresponda a la versión oficial deseada de la acción.

También se recomienda revisar periódicamente las actualizaciones de seguridad y las nuevas versiones de las acciones utilizadas.

## 4. Riesgos de inyección en comandos

Se revisaron los bloques `run:` de los cuatro workflows buscando interpolaciones directas de expresiones del contexto de GitHub, especialmente:

```yaml
${{ github.event... }}
```

No se encontraron interpolaciones directas de datos del evento de GitHub dentro de los comandos `run:` examinados.

En `actualizar-perfil.yml`, el token se entrega mediante una variable de entorno:

```yaml
env:
  GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

Este enfoque evita insertar directamente el valor del secreto dentro del texto del comando.

### 4.1. Recomendaciones preventivas

- No interpolar directamente datos controlados por usuarios dentro de bloques `run:`.
- Cuando sea necesario utilizar valores del contexto de GitHub, pasarlos mediante variables de entorno y validarlos antes de utilizarlos.
- Evitar construir comandos de shell concatenando entradas externas.
- Mantener los secretos fuera de los argumentos visibles de los comandos.
- Revisar especialmente los workflows que se ejecutan ante eventos de pull request.

## 5. Recomendaciones para fortalecer la cadena de suministro

Se proponen las siguientes medidas:

1. Fijar las acciones externas mediante SHA completos e incluir comentarios con sus versiones.
2. Aplicar el principio de mínimo privilegio en cada workflow y job.
3. Reservar `contents: write` exclusivamente para el job que actualiza los README.
4. Mantener `contents: read` en los workflows de enlaces, lint y pruebas.
5. Revisar periódicamente las versiones y los avisos de seguridad de las acciones utilizadas.
6. Validar las entradas externas antes de utilizarlas en comandos.
7. Evitar exponer secretos a workflows que no los necesitan.
8. Revisar los cambios de workflows en los pull requests antes de integrarlos.

## 6. Conclusión

La auditoría identifica una separación adecuada de permisos de lectura y escritura: tres workflows utilizan `contents: read`, mientras que el workflow de actualización del perfil requiere `contents: write` para publicar los cambios en los README.

Se identificó que dos acciones están fijadas mediante SHA completos y que las demás utilizan etiquetas de versión. Se recomienda completar el pinneado mediante SHA para mejorar la integridad y reproducibilidad de la cadena de suministro.

Finalmente, no se encontraron interpolaciones directas de expresiones `github.event` en los bloques `run:` revisados. Se recomienda conservar las prácticas preventivas descritas para evitar futuras vulnerabilidades.
