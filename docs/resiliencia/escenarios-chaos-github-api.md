# Escenarios de fallo ante la API de GitHub

Análisis de cómo responde `scripts/actualizar_perfil.py` cuando la API de GitHub (REST y GraphQL) o la
configuración fallan. Para cada escenario se indica si el fallo es **fatal** (la ejecución termina con
código 1 y no se modifica ningún archivo) o una **degradación segura** (la ejecución sigue y solo se omite
o se vacía un bloque automático), y cómo reproducirlo sin conexión en pruebas.

## Cómo está armada la resiliencia

La ejecución pasa por tres capas. Lo que pase en cada una decide el resultado:

1. **Cliente HTTP** (`scripts/perfil/github_api.py`, `ClienteGitHub._hacer_peticion`):
   - Errores 5xx: hasta 3 intentos, con esperas de 1 s y 2 s (`time.sleep(2**intento)`); si los tres fallan
     lanza `RuntimeError("Error de servidor <código> tras 3 intentos: <mensaje>")`.
   - Errores 4xx (incluidos 403 y 429): sin reintento; lanza
     `RuntimeError("Error de cliente <código>: <mensaje>")`. No lee `Retry-After` ni
     `X-RateLimit-Reset`.
   - `URLError` (error de red, incluido un timeout al conectar): hasta 3 intentos y luego
     `RuntimeError("Error de red: <motivo>")`.
   - `urlopen(req)` se llama sin `timeout`: sin un límite global de socket, una conexión que no responde
     puede quedar esperando.
   - GraphQL: si la respuesta trae `errors`, lanza `RuntimeError("Errores en la consulta GraphQL: ...")`.
2. **Consultas** (`scripts/perfil/consultas.py`): `_con_reintentos` repite la consulta **solo** si la
   excepción es `TimeoutError` o su clase contiene `timeout` en el nombre (`MAX_INTENTOS = 2`). Tras el
   segundo timeout registra un error y devuelve `None` en lugar de lanzar. Cualquier otra excepción
   (por ejemplo el `RuntimeError` del cliente) se propaga.
3. **Orquestador** (`obtener_datos()` en `scripts/actualizar_perfil.py`):
   - Repositorios (`obtener_repos`) y aportes (`obtener_aportes`) son imprescindibles: una excepción se
     propaga hasta `main()`, que registra `Falló la obtención de datos: ...`, imprime
     `Ejecución FALLIDA: no se modificó ningún archivo.` y devuelve 1.
   - Lenguajes (`obtener_lenguajes`) y primeras issues (`obtener_primeras_issues`) son opcionales: una
     excepción se registra como advertencia y su dato queda en `None`. Después `generar_bloques()` omite
     ese bloque (`Se omite el bloque '<nombre>': faltan sus datos.`) y el README conserva su contenido
     anterior.

## Resumen

| # | Escenario | Dónde ocurre | Resultado | Tipo |
| --- | --- | --- | --- | --- |
| 1 | HTTP 403 rate-limit | Repos o aportes | Excepción, `main()` devuelve 1 | Fatal |
| 1 | HTTP 403 rate-limit | Lenguajes o primeras issues | Se omite el bloque | Degradación segura |
| 2 | HTTP 429 | Igual que el 403 (sin reintento) | Igual que el 403 | Fatal o degradación segura |
| 3 | HTTP 502/504 | Cualquier petición | 3 intentos; si se recupera, transparente; si no, como un 4xx | Fatal o degradación segura |
| 4 | Timeout parcial en `obtener_lenguajes` | Lenguajes | El repo afectado queda con `{}`; el bloque se genera con el resto | Degradación (puede vaciar el bloque) |
| 5 | Fallo en `obtener_primeras_issues` | Primeras issues | Se omite el bloque; con timeout, el bloque se genera vacío | Degradación segura / vacía |
| 6 | Repositorio archivado o vacío | Filtro y consultas | El archivado no se consulta; el vacío aporta cero | Sin fallo |
| 7 | `config/perfil.json` corrupto | Antes de la API | `main()` devuelve 1 sin crear el cliente | Fatal |

## Escenarios

### 1. HTTP 403 por rate-limit

**Comportamiento:** el cliente no reintenta y lanza `RuntimeError("Error de cliente 403: API rate limit
exceeded")` en el primer intento.

- En `obtener_repos` (REST `/users/{usuario}/repos`) o en `obtener_aportes` (GraphQL): la excepción llega
  a `main()`. **Fatal:** devuelve 1 y no se toca ningún README.
- En `obtener_lenguajes` u `obtener_primeras_issues`: `obtener_datos()` la captura, registra
  `No se pudieron obtener los lenguajes: ...` o `No se pudieron obtener las primeras issues: ...` y deja el
  dato en `None`. **Degradación segura:** el bloque `lenguajes` o `primeras-issues` se omite y conserva su
  contenido anterior.
- Sin `GITHUB_TOKEN`, `main()` advierte que la API limita a 60 consultas por hora, lo que hace más probable
  este escenario. El procedimiento operativo está en `docs/runbook-fallos-automatizacion.md` (sección
  «Rate-limit 403»).

**Reproducción offline:**

```python
from unittest.mock import MagicMock
import pytest
import actualizar_perfil as ap


def test_403_en_repos_es_fatal():
    cliente = MagicMock()
    cliente.rest.side_effect = RuntimeError("Error de cliente 403: API rate limit exceeded")
    with pytest.raises(RuntimeError, match="403"):
        ap.obtener_datos(cliente, {"usuario": "sis-inf"})
```

Para la variante degradada, el `side_effect` del mock lanza el error solo cuando la ruta contiene
`/languages` o es `/search/issues`, y se comprueba que `datos["porcentajes"]` o `datos["primeras_issues"]`
sea `None`. Para el nivel HTTP, se parchea `urllib.request.urlopen` con un `HTTPError` 403, como en
`tests/test_github_api.py`, y se comprueba que se llama una sola vez.

### 2. HTTP 429 (demasiadas peticiones)

**Comportamiento:** idéntico al 403, porque `_hacer_peticion` trata igual todo el rango 4xx: un solo intento
y `RuntimeError("Error de cliente 429: <mensaje>")`. No se respeta `Retry-After`. Es **fatal** si ocurre en
repositorios o aportes y **degradación segura** si ocurre en lenguajes o primeras issues.

**Reproducción offline:**

```python
import io
import json
import urllib.error
from unittest.mock import MagicMock
import pytest
from perfil.github_api import ClienteGitHub


def test_429_no_se_reintenta(monkeypatch):
    error = urllib.error.HTTPError(
        "https://api.github.com/x", 429, "HTTP Error", {},
        io.BytesIO(json.dumps({"message": "Too Many Requests"}).encode()),
    )
    abrir = MagicMock(side_effect=error)
    monkeypatch.setattr("urllib.request.urlopen", abrir)
    with pytest.raises(RuntimeError, match="Error de cliente 429"):
        ClienteGitHub("token").rest("/x")
    assert abrir.call_count == 1
```

### 3. HTTP 502 / 504 (error del servidor o gateway)

**Comportamiento:** el cliente reintenta hasta 3 veces con esperas de 1 s y 2 s. Si un reintento responde
bien, el fallo es transparente. Si los tres fallan, lanza
`RuntimeError("Error de servidor 502 tras 3 intentos: <mensaje>")` (o `504`), y desde ahí sigue la misma
regla que los 4xx: **fatal** en repositorios o aportes, **degradación segura** en lenguajes o primeras
issues. En el peor caso la ejecución tarda unos 3 s más por petición fallida.

**Reproducción offline:** el caso «falla y luego responde» ya está cubierto por
`test_reintenta_ante_502_y_luego_exito` en `tests/test_github_api.py`. Para el agotamiento de reintentos:

```python
def test_504_agota_reintentos(monkeypatch):
    error = urllib.error.HTTPError(
        "https://api.github.com/x", 504, "HTTP Error", {},
        io.BytesIO(json.dumps({"message": "Gateway Timeout"}).encode()),
    )
    abrir = MagicMock(side_effect=error)
    dormir = MagicMock()
    monkeypatch.setattr("urllib.request.urlopen", abrir)
    monkeypatch.setattr("perfil.github_api.time.sleep", dormir)
    with pytest.raises(RuntimeError, match="Error de servidor 504 tras 3 intentos"):
        ClienteGitHub("token").rest("/x")
    assert abrir.call_count == 3
    assert [c.args[0] for c in dormir.call_args_list] == [1, 2]
```

(Usa los mismos imports que el ejemplo del escenario 2. Parchear `time.sleep` evita que la prueba espere.)

### 4. Timeout parcial en `obtener_lenguajes`

**Comportamiento:** `obtener_lenguajes` consulta `/repos/{owner}/{repo}/languages` repositorio por
repositorio. Hay dos casos según cómo llegue el timeout:

- **`TimeoutError` directo** (por ejemplo, un timeout de lectura del socket): `_con_reintentos` repite la
  consulta una vez; si vuelve a fallar, registra `Timeout en consulta REST ... después de 2 intentos.` y
  devuelve `None`. Ese repositorio queda con `{}` y los demás conservan sus datos. No se lanza ninguna
  excepción, así que `obtener_datos()` no registra advertencia. **Degradación**, pero no siempre segura:
  si el timeout afecta a todos los repositorios, `porcentajes` queda en `[]` (no en `None`), y el bloque
  `lenguajes` se genera vacío y reemplaza el contenido anterior del README.
- **Timeout al conectar:** `urllib` lo envuelve en `URLError`, el cliente lo reintenta 3 veces y lanza
  `RuntimeError("Error de red: ...")`. Como `RuntimeError` no es un timeout para `_con_reintentos`, se
  propaga; `obtener_datos()` registra `No se pudieron obtener los lenguajes: ...` y **omite** el bloque
  (degradación segura).

**Reproducción offline:**

```python
def ruta_ok(ruta, params=None):
    if ruta.startswith("/users/"):
        return [{"name": "a", "full_name": "sis-inf/a", "pushed_at": "2",
                 "stargazers_count": 1, "forks_count": 0}]
    if ruta == "/search/issues":
        return {"total_count": 0, "items": []}
    return {"Python": 100}


def test_timeout_en_lenguajes_vacia_porcentajes():
    def rest(ruta, params=None):
        if "/languages" in ruta:
            raise TimeoutError("timed out")
        return ruta_ok(ruta, params)

    cliente = MagicMock()
    cliente.rest.side_effect = rest
    cliente.graphql.return_value = {"repository": None}
    datos = ap.obtener_datos(cliente, {"usuario": "sis-inf"})
    assert datos["porcentajes"] == []
    llamadas = [c for c in cliente.rest.call_args_list if "/languages" in c.args[0]]
    assert len(llamadas) == 2
```

Para un timeout **parcial**, el mock lanza `TimeoutError` solo para un repositorio y devuelve lenguajes
para los demás; los porcentajes se calculan sin el repositorio afectado.

### 5. Fallo en `obtener_primeras_issues`

**Comportamiento:** la búsqueda REST `/search/issues` (issues abiertas con `good first issue`) es opcional.

- Con un `RuntimeError` (4xx, 5xx agotado, error de red o GraphQL): `obtener_datos()` registra
  `No se pudieron obtener las primeras issues: ...` y deja `primeras_issues` en `None`. El bloque
  `primeras-issues` se omite y conserva su contenido anterior. **Degradación segura.**
- Con dos `TimeoutError` seguidos: `_rest` devuelve `None` y la función responde
  `{"total": 0, "items": []}`. El bloque se genera como si no hubiera issues y reemplaza el contenido
  anterior. **Degradación que vacía el bloque.**

**Reproducción offline:**

```python
def test_fallo_en_primeras_issues_omite_el_bloque():
    def rest(ruta, params=None):
        if ruta == "/search/issues":
            raise RuntimeError("Error de servidor 502 tras 3 intentos: Bad Gateway")
        return ruta_ok(ruta, params)

    cliente = MagicMock()
    cliente.rest.side_effect = rest
    cliente.graphql.return_value = {"repository": None}
    datos = ap.obtener_datos(cliente, {"usuario": "sis-inf"})
    assert datos["primeras_issues"] is None
    assert datos["porcentajes"] == [("Python", 100.0)]
```

Cambiando el `raise` por `raise TimeoutError("timed out")`, `datos["primeras_issues"]` pasa a ser
`{"total": 0, "items": []}`.

### 6. Repositorio archivado o vacío

**Comportamiento:**

- **Archivado:** `filtrar_repos()` descarta todo repositorio con `archived: true` (también privados, forks,
  los de `repos_excluidos` y los que tienen el topic `no-perfil`) antes de consultar aportes y lenguajes. No
  aparece en proyectos ni suma estrellas o forks en las cifras. **Sin fallo.**
- **Vacío** (sin commits): GraphQL devuelve `defaultBranchRef: null` y `_commits_directos` corta sin
  commits; sin PRs fusionados, `_prs_fusionados` tampoco agrega nada. Si `/languages` responde `{}`, el
  repositorio no suma bytes. Sigue apareciendo en el bloque de proyectos. **Sin fallo.**

**Reproducción offline:**

```python
def test_archivado_se_filtra_y_vacio_no_falla():
    repos = [
        {"name": "a", "full_name": "sis-inf/a", "pushed_at": "2",
         "stargazers_count": 1, "forks_count": 0},
        {"name": "b", "full_name": "sis-inf/b", "archived": True,
         "stargazers_count": 5, "forks_count": 5},
    ]
    cliente = MagicMock()
    cliente.rest.side_effect = (
        lambda ruta, params=None: repos if ruta.startswith("/users/") else ruta_ok(ruta, params)
    )
    cliente.graphql.return_value = {"repository": None}
    datos = ap.obtener_datos(cliente, {"usuario": "sis-inf"})
    assert [r["name"] for r in datos["repos"]] == ["a"]
    assert datos["aportes"] == []
    assert datos["cifras"]["estrellas"] == 1
```

### 7. `config/perfil.json` corrupto

**Comportamiento:** `cargar_configuracion()` captura `OSError` y `ValueError` (JSON inválido), registra
`No se pudo leer <ruta>: <error>` y devuelve `None`; `main()` devuelve 1 **antes** de crear el cliente, así
que no se hace ninguna petición ni se modifica ningún archivo. **Fatal, pero sin efectos.** Si el JSON es
válido pero falta la clave `usuario`, `obtener_datos()` lanza `KeyError: 'usuario'` y `main()` termina
igual que en un fallo fatal de la API (código 1, `Ejecución FALLIDA: no se modificó ningún archivo.`).

**Reproducción offline:**

```python
def test_config_corrupta_termina_sin_llamar_a_la_api(tmp_path, monkeypatch):
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "perfil.json").write_text("{ corrupto", encoding="utf-8")
    cliente = MagicMock()
    monkeypatch.setattr(ap, "RAIZ", str(tmp_path))
    monkeypatch.setattr(ap, "ClienteGitHub", cliente)
    assert ap.main() == 1
    assert not cliente.called
```

## Notas para las pruebas

- Ninguna reproducción hace peticiones reales: se usan `monkeypatch` y `unittest.mock.MagicMock`, como pide
  `docs/guia-pruebas.md`. Los ejemplos suponen `pythonpath = ["scripts"]` (configurado en
  `pyproject.toml`), por eso importan `actualizar_perfil` y `perfil.*`.
- `tests/fixtures/github_api_offline.json` trae respuestas REST y GraphQL de ejemplo que pueden servir de
  base para los mocks.
- Los ejemplos documentan el comportamiento actual; no forman parte de la suite de `tests/`.
