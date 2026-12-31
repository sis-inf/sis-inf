# Runbook de fallos de la automatización

**Fecha de revisión:** 7 de diciembre de 2026

## 1. Objetivo

Guiar a quien mantiene el perfil `sis-inf` cuando falla alguno de los cuatro workflows automáticos: identificar la causa, resolverla, validar el arreglo en local antes de hacer push y relanzar la ejecución cuando corresponda.

## 2. Workflows cubiertos

| Workflow | Archivo | Cuándo corre | Qué hace |
| --- | --- | --- | --- |
| Actualizar perfil | [actualizar-perfil.yml](https://github.com/sis-inf/sis-inf/blob/dev/.github/workflows/actualizar-perfil.yml) | Todos los días a las 06:00 UTC (02:00 en Bolivia) y de forma manual | Genera los bloques automáticos de los README con la API de GitHub y hace commit en `main` si cambiaron |
| Enlaces rotos | [enlaces.yml](https://github.com/sis-inf/sis-inf/blob/dev/.github/workflows/enlaces.yml) | En cada pull request y los lunes a las 06:00 UTC | Verifica con `lychee` los enlaces de todos los `.md` |
| Markdown Lint | [markdown-lint.yml](https://github.com/sis-inf/sis-inf/blob/dev/.github/workflows/markdown-lint.yml) | En cada pull request y en cada push a `main` | Ejecuta `markdownlint-cli2` sobre todos los `.md` |
| Pruebas Python | [pruebas.yml](https://github.com/sis-inf/sis-inf/blob/dev/.github/workflows/pruebas.yml) | En pull requests que tocan `scripts/`, `tests/`, `config/` o `pyproject.toml` | Ejecuta `pytest -q` con Python 3.12 |

## 3. Primeros pasos ante cualquier fallo

1. Abre la pestaña **Actions** del repositorio y localiza la ejecución con la cruz roja.
2. Entra al job y abre el paso que falló; el mensaje de error está al final de ese paso.
3. Ubica el workflow en la tabla anterior y ve a su sección de este documento.
4. Reproduce el fallo en local con el comando indicado.
5. Corrige en una rama, haz push y comprueba que el workflow pase.

En los pull requests que vienen de forks, los workflows pueden quedar esperando la aprobación de un mantenedor antes de ejecutarse. Eso no es un fallo.

## 4. Requisitos locales

| Herramienta | Para qué sirve | Cómo obtenerla |
| --- | --- | --- |
| Git | Revisar y restaurar cambios | [git-scm.com](https://git-scm.com/downloads) |
| Python 3.12 o superior | Pruebas y scripts del perfil | `python --version` para comprobarlo |
| pytest | Pruebas | `python -m pip install pytest` |
| Node.js | `markdownlint-cli2` mediante `npx` | `winget install OpenJS.NodeJS.LTS --source winget` en Windows |
| lychee | Verificación de enlaces | `winget install lycheeverse.lychee --source winget` en Windows; otros sistemas en la [documentación de lychee](https://github.com/lycheeverse/lychee) |

En PowerShell de Windows, si la ejecución de scripts está bloqueada, usa `npx.cmd` en lugar de `npx`.

## 5. Actualizar perfil: mensajes frecuentes

| Mensaje en el log | Qué significa | Qué hacer |
| --- | --- | --- |
| `Error de cliente 403: ...` | Límite de consultas o permisos insuficientes | Ver las secciones 6 y 7 |
| `Error de servidor 5xx tras 3 intentos` | GitHub tuvo un problema temporal | Esperar y relanzar (sección 12) |
| `Error de red: ...` | Falló la conexión del runner | Relanzar (sección 12) |
| `No se pudo leer .../config/perfil.json` | El archivo falta o no es un JSON válido | Revisar `config/perfil.json` |
| `Falló la obtención de datos` | Fallaron los repositorios o los aportes, que son imprescindibles | Leer el error de la línea anterior |
| `No se pudieron obtener los lenguajes` o `las primeras issues` | Datos opcionales; el bloque se omite | El job termina bien; revisar si persiste |
| `Falta el bloque '...'` | Falta un marcador en el README | Ver la sección 10 |

Cuando falla la obtención de datos, el script termina con código 1 y escribe `Ejecución FALLIDA: no se modificó ningún archivo`. No queda nada a medias.

## 6. Rate-limit 403

**Síntomas:**

- El log muestra `Error de cliente 403` con un mensaje sobre el límite de consultas.
- El script avisa `No se detectó GITHUB_TOKEN: la API limita a 60 consultas por hora` cuando se ejecuta sin token.

**Causas:**

- Sin token, la API de GitHub permite solo 60 consultas por hora.
- Con token, se puede alcanzar el límite por hora o un límite secundario por demasiadas peticiones seguidas.
- El cliente reintenta solo los errores 5xx y los de red. Un 403 no se reintenta: falla de inmediato.

**Solución:**

1. Espera a que se reinicie el límite (normalmente en menos de una hora).
2. Relanza el workflow manualmente (sección 12).
3. Si ocurre seguido, revisa si hay otros procesos usando el mismo token o si aumentó la cantidad de repositorios incluidos en `config/perfil.json`.

**Reproducir en local:**

El script **modifica** `README.md` y `README.en.md`. Ejecútalo solo para diagnosticar y restaura los archivos después.

```powershell
$env:GITHUB_TOKEN = "TU_TOKEN"
python scripts/actualizar_perfil.py
Remove-Item Env:GITHUB_TOKEN
git restore README.md README.en.md
git status
```

No pegues tu token en issues, commits ni capturas. `git status` debe quedar limpio.

## 7. Expiración y permisos de GITHUB_TOKEN

**Síntomas:**

- El paso `Commit y push si cambió el README` falla con `Permission denied to github-actions[bot]`, `protected branch hook declined` o `failed to push some refs`.
- El paso `Generar secciones del perfil` falla con 401 o 403.

**Causas:**

- `GITHUB_TOKEN` lo genera GitHub en cada ejecución y deja de ser válido cuando termina el job. No hay un token que renovar.
- El workflow declara `contents: write` para poder hacer `git push origin HEAD:main`. Ese push puede fallar si la configuración del repositorio limita el token a solo lectura o si `main` tiene una regla de protección que no permite a `github-actions[bot]`.
- Los otros tres workflows declaran `contents: read`, por lo que no pueden escribir en el repositorio.
- Los pull requests desde forks reciben un token de solo lectura.

**Solución (requiere permisos de administrador del repositorio):**

1. Entra a **Settings → Actions → General → Workflow permissions** y comprueba que el token pueda escribir.
2. Entra a **Settings → Branches** y revisa si las reglas de `main` permiten el push del bot.
3. Verifica que `permissions: contents: write` siga declarado en `actualizar-perfil.yml`.
4. Relanza el workflow (sección 12).

## 8. Enlaces externos caídos en lychee

**Síntomas:**

- El workflow `Enlaces rotos` falla con líneas como `[404] https://... Rejected status code`.
- Falla un lunes por la mañana sin que nadie haya cambiado nada: la ejecución programada encontró un enlace que dejó de existir.

**Causas:**

- La página fue movida o eliminada (404).
- El sitio bloquea a los verificadores automáticos (403) o tarda demasiado.
- Límite de consultas del sitio (429). Este código ya está aceptado en [lychee.toml](https://github.com/sis-inf/sis-inf/blob/dev/lychee.toml).

**Solución:**

1. Abre el enlace en el navegador.
2. Si está caído, reemplázalo por la URL vigente o elimínalo del documento.
3. Si funciona en el navegador y solo falla en el verificador, evalúa excluirlo en `lychee.toml` con un pull request aparte.
4. Si fue una caída temporal, usa **Re-run jobs** en la ejecución fallida.

**Reproducir en local:**

```powershell
lychee --no-progress "**/*.md"
```

Para revisar solo tu archivo:

```powershell
lychee --no-progress "docs/mi-archivo.md"
```

La configuración de reintentos y exclusiones se lee automáticamente de `lychee.toml`.

## 9. Fallos de markdownlint

**Síntomas:**

- El workflow `Markdown Lint` falla con líneas como `archivo.md:10 error MD032/blanks-around-lists`.

**Causas más comunes:**

| Regla | Problema | Corrección |
| --- | --- | --- |
| MD022 | Título sin línea en blanco antes o después | Agregar una línea en blanco |
| MD032 | Lista sin línea en blanco antes o después | Agregar una línea en blanco |
| MD034 | URL sin formato de enlace | Usar `[texto](url)` o `<url>` |
| MD029 | Numeración de lista incorrecta | Corregir la numeración |
| MD060 | Barras de tabla sin espacios | Agregar un espacio a cada lado de las barras verticales |

Las reglas MD013, MD033 y MD041 están desactivadas en [.markdownlint.jsonc](https://github.com/sis-inf/sis-inf/blob/dev/.markdownlint.jsonc).

**Reproducir en local:**

```powershell
npx markdownlint-cli2 "**/*.md"
```

Para revisar solo tu archivo y corregir lo que sea automático:

```powershell
npx markdownlint-cli2 "docs/mi-archivo.md"
npx markdownlint-cli2 --fix "docs/mi-archivo.md"
```

Si el resultado incluye errores de archivos que no modificaste, no los corrijas en tu pull request.

## 10. Marcadores rotos en el README

**Síntomas:**

- El log de `actualizar-perfil` muestra `Falta el bloque '...' en README.md; se continúa`.
- Un bloque automático del perfil deja de actualizarse.

**Causas:**

- Se borró o se editó un marcador como `<!-- auto:cifras -->` o `<!-- /auto:cifras -->`.
- Se solaparon dos bloques en lugar de anidarlos.

El orquestador **no falla** cuando falta un marcador: avisa y sigue, así que el job puede aparecer en verde aunque un bloque no se actualice.

**Tipos de marcador reconocidos:**

| Marcador de apertura | Marcador de cierre |
| --- | --- |
| `<!-- seccion:nombre -->` | `<!-- /seccion:nombre -->` |
| `<!-- auto:nombre -->` | `<!-- /auto:nombre -->` |
| `<!-- INICIO: nombre -->` | `<!-- FIN: nombre -->` |

**Reproducir en local:**

```powershell
python scripts/perfil/validar_perfil.py
python scripts/perfil/validar_perfil.py README.md
```

La salida muestra la línea y el problema, por ejemplo `no tiene cierre`, `sin apertura` o `solapado`. El script termina con código 0 si todo es válido y con 1 si no. Este validador no forma parte de ningún workflow: hay que ejecutarlo a mano antes de hacer push.

**Solución:**

1. Compara con la versión de `dev` usando `git diff upstream/dev -- README.md`.
2. Restaura el marcador faltante.
3. Vuelve a ejecutar el validador hasta que muestre solo líneas válidas.

## 11. Fallos de pruebas

**Síntomas:**

- El workflow `Pruebas Python` falla en el paso `Ejecutar pruebas` con `FAILED` o con errores de importación.

**Causas:**

- Se cambió algo en `scripts/`, `config/` o `pyproject.toml` sin actualizar las pruebas de `tests/`.
- Falta instalar `pytest` o se usa una versión de Python distinta de 3.12.

**Reproducir en local:**

```powershell
python -m pip install pytest
python -m pytest -q
```

Para detenerse en la primera falla o ejecutar un solo archivo:

```powershell
python -m pytest -x -q
python -m pytest tests/test_readme.py -q
```

La configuración de `pytest` está en `pyproject.toml` (`testpaths` y `pythonpath`).

## 12. Relanzar manualmente actualizar-perfil.yml

El workflow tiene el disparador `workflow_dispatch`, por lo que se puede ejecutar a mano.

**Desde la web (requiere permiso de escritura):**

1. Entra a la pestaña **Actions** del repositorio.
2. Elige **Actualizar perfil** en la lista de la izquierda.
3. Pulsa **Run workflow**.
4. Selecciona la rama `main` y pulsa el botón verde **Run workflow**.

**Desde la terminal con GitHub CLI:**

```bash
gh workflow run actualizar-perfil.yml --ref main
gh run list --workflow actualizar-perfil.yml --limit 3
```

**Cómo comprobar que funcionó:**

- Si los README cambiaron, aparece un commit `chore: actualizar perfil` del bot `github-actions[bot]` en `main`.
- Si no hubo cambios, el log muestra `Sin cambios en README.md ni README.en.md` y el job termina en verde.

Hay un solo grupo de concurrencia (`actualizar-perfil`): si ya hay una ejecución en curso, la nueva espera su turno. Cada ejecución tiene un límite de 10 minutos.

## 13. Checklist antes de hacer push

| Si modificaste | Ejecuta |
| --- | --- |
| `scripts/`, `tests/`, `config/` o `pyproject.toml` | `python -m pytest -q` |
| `README.md` o `README.en.md` | `python scripts/perfil/validar_perfil.py` |
| Cualquier archivo `.md` | `npx markdownlint-cli2 "ruta/del/archivo.md"` |
| Cualquier archivo `.md` con enlaces | `lychee --no-progress "ruta/del/archivo.md"` |

Antes de abrir el pull request, ejecuta `git status` y confirma que solo aparecen los archivos que querías cambiar.

## 14. Limitaciones

- Este runbook describe el comportamiento de los scripts y workflows a la fecha de revisión. Si cambian, hay que actualizarlo.
- Los ajustes del repositorio (permisos de Actions y reglas de ramas) no están en el código; deben verificarlos quienes administran el repositorio.
- Al validar todo el repositorio pueden aparecer errores en archivos que no son tuyos. Valida solo los archivos que modificaste.
