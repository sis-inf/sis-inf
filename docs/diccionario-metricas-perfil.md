# Diccionario de métricas del perfil SIS-INF

## Alcance y fuentes

Este documento describe cómo la implementación obtiene, filtra y presenta
las cifras del perfil. Las métricas se calculan sobre los repositorios
incluidos y sobre las respuestas disponibles en cada actualización; no son
un censo histórico de toda la actividad de GitHub.

Fuentes de implementación:

- [Configuración del perfil](https://github.com/sis-inf/sis-inf/blob/dev/config/perfil.json).
- [Filtros de repositorios](https://github.com/sis-inf/sis-inf/blob/dev/scripts/perfil/repos.py).
- [Consultas y paginación](https://github.com/sis-inf/sis-inf/blob/dev/scripts/perfil/consultas.py).
- [Cómputo de aportes](https://github.com/sis-inf/sis-inf/blob/dev/scripts/perfil/aportes.py).
- [Cómputo de lenguajes](https://github.com/sis-inf/sis-inf/blob/dev/scripts/perfil/lenguajes.py).
- [Cifras e insignias](https://github.com/sis-inf/sis-inf/blob/dev/scripts/perfil/secciones/cifras.py).
- [Orquestador](https://github.com/sis-inf/sis-inf/blob/dev/scripts/actualizar_perfil.py).
- [Actualización automática](https://github.com/sis-inf/sis-inf/blob/dev/.github/workflows/actualizar-perfil.yml).

## Universo de repositorios

La consulta REST `/users/{usuario}/repos` usa `type=owner` y `per_page=100`;
el cliente sigue las páginas del encabezado `Link`. El usuario configurado
es `sis-inf`.

`filtrar_repos` descarta repositorios privados, forks, archivados, nombres
cortos o completos incluidos en `repos_excluidos` y repositorios con algún
topic de exclusión. Los restantes se ordenan por `pushed_at` descendente;
una fecha ausente se trata como una cadena vacía.

La configuración actual excluye los nombres `proyecto-base` y `sis-inf`,
y el topic `no-perfil`. Esas comparaciones se realizan con los valores
recibidos, sin normalizarlos a minúsculas. La función también admite una
lista de topics de exclusión.

Un repositorio sin lenguaje o con cero bytes no se excluye por ese motivo:
sigue contando como proyecto y aporta sus estrellas y forks, pero no suma
bytes a la distribución de lenguajes. Un repositorio vacío tampoco tiene
un filtro específico de exclusión en `filtrar_repos`.

## Cifras del perfil

| Métrica | Regla de cálculo | Unidad |
| --- | --- | --- |
| Proyectos | Cantidad de repositorios después de los filtros | Repositorios |
| Estrellas | Suma de `stargazers_count` de los repositorios incluidos | Estrellas |
| Forks | Suma de `forks_count` de los repositorios incluidos | Forks recibidos |
| Colaboradores | Cantidad de filas contables en el resultado de `contar_aportes` | Cuentas |
| Aportes | Suma de `aportes` de todas esas filas | PR aceptados más commits directos |

El indicador de forks cuenta los forks recibidos por los proyectos incluidos;
no incorpora como proyectos los repositorios que son forks de otros.
Las insignias representan una consulta del momento, sin restar una medición
anterior ni calcular tasas de crecimiento.

### Ejemplo de cifras

Si se incluyen tres repositorios con estrellas `[4, 2, 0]` y forks
`[2, 1, 0]`, el perfil muestra 3 proyectos, 6 estrellas y 3 forks.
Si los dos colaboradores contables suman 4 y 3 aportes, muestra
2 colaboradores y 7 aportes.

## Aportes y ranking de colaboradores

### PR aceptados

La consulta GraphQL solicita `pullRequests(states: [MERGED])`, en páginas
de 100 elementos. Cada PR fusionado cuenta como un aporte a su autor,
independientemente de cuántos commits contenga. Un PR abierto o cerrado
sin fusionar no es un PR aceptado.

### Commits directos y rama principal

La consulta recorre `defaultBranchRef`, es decir, la rama predeterminada
de cada repositorio. Cuando esa rama es `main`, se cuentan los commits
directos de `main`; el código no fija literalmente ese nombre para todos
los repositorios ni consulta automáticamente `dev`.

Se descartan los commits con PR asociados, los commits de fusión con más
de un padre y los que no tienen una cuenta vinculada en `author.user`.
Cada commit restante cuenta como un aporte. Así se evita sumar de nuevo,
como commit directo, un cambio que llegó mediante un PR.

La capa de conteo suma elementos recibidos; no deduplica por SHA ni por
número de PR. Las consultas y la paginación deben entregar cada elemento
una sola vez.

### Exclusión de cuentas

No se cuentan el login `ghost`, los logins terminados en `[bot]` ni las
cuentas de `cuentas_excluidas`. Estas comprobaciones usan `casefold`, por
lo que no distinguen mayúsculas. Actualmente se excluye la cuenta `sis-inf`;
`github-actions[bot]` y `dependabot[bot]` quedan fuera por su sufijo.

Un autor ausente o sin login válido se convierte en `ghost`. La extracción
admite `autor`, `user` y `author`, además de estructuras anidadas con
`user` o `author`. El login original se conserva en el conteo: el uso de
`casefold` para excluir y ordenar no fusiona dos claves de login diferentes.

### Fórmula y orden

Para cada cuenta contable:

```text
aportes = número de PR fusionados + número de commits directos
```

El orden aplicado por `_clave_orden` es:

1. Mayor número total de aportes.
2. Mayor número de PR, si empatan en aportes.
3. Login en orden alfabético usando `casefold`.
4. Login original, como desempate determinista adicional.

Este es el orden del resultado de `contar_aportes`. La sección visual
`secciones/colaboradores.py` vuelve a ordenar por total descendente y por
login en minúsculas; en esa presentación el desempate por número de PR
no se conserva. Conviene distinguir el resultado del conteo del orden
que aparece finalmente en el README.

`top_colaboradores`, actualmente 20, limita únicamente la cuadrícula de
avatares. El desplegable contiene la tabla completa de colaboradores.
Ese límite visual no reduce las cifras globales de colaboradores o aportes.

### Ejemplo de aportes y exclusiones

| Cuenta | PR fusionados | Commits directos | Aportes contables |
| --- | ---: | ---: | ---: |
| ana | 2 | 2 | 4 |
| bruno | 2 | 1 | 3 |
| dependabot[bot] | 1 | 0 | 0, cuenta excluida |
| sis-inf | 1 | 0 | 0, cuenta excluida |
| ghost | 1 | 0 | 0, autor sin identidad |

El resultado tiene dos colaboradores y siete aportes. Si Ana tuviera
1 PR y 2 commits, y Bruno 2 PR y 1 commit, ambos sumarían 3 aportes,
el resultado de `contar_aportes` colocaría primero a Bruno por tener más PR.
La presentación del README volvería a ordenar ese empate alfabéticamente,
mostrando primero a Ana.

## Lenguajes y porcentajes

Se consulta `/repos/{owner}/{repo}/languages` para cada repositorio incluido.
Los valores representan bytes por lenguaje, no líneas de código, cantidad
de archivos, commits ni horas de trabajo.

`sumar_lenguajes` suma los bytes del mismo lenguaje entre repositorios.
`porcentajes` usa únicamente cantidades positivas para el denominador;
si la suma es cero o negativa, devuelve una lista vacía.

```text
porcentaje del lenguaje = 100 × bytes del lenguaje / suma de bytes positivos
```

El umbral predeterminado es 1.0%. Los lenguajes con un porcentaje
estrictamente menor se agrupan en `Otros`; uno con exactamente 1.0%
se mantiene separado. La decisión se toma antes del redondeo.

La lista se ordena por bytes descendentes y, si empatan, por el nombre del
lenguaje. Cada porcentaje se redondea a un decimal. No se reajustan los
resultados para obligar a que sumen 100.0%: tres partes iguales pueden
mostrarse como 33.3%, 33.3% y 33.3%, cuya suma es 99.9%.

### Ejemplo de lenguajes

Un repositorio aporta 300 bytes de Python y 2 de Shell; otro aporta
200 de JavaScript; el tercero no tiene lenguajes. Hay 502 bytes positivos.

| Grupo mostrado | Bytes | Porcentaje redondeado |
| --- | ---: | ---: |
| Python | 300 | 59.8% |
| JavaScript | 200 | 39.8% |
| Otros, que agrupa Shell | 2 | 0.4% |

Shell se agrupa porque `2 × 100 / 502` es menor que 1.0%. El repositorio
sin lenguaje cuenta en proyectos, pero no altera el denominador de bytes.

## Primeras issues

La búsqueda usa `user:sis-inf`, la etiqueta exacta `good first issue`,
estado abierto y `is:issue`. El total es el `total_count` de esa búsqueda;
no es el número de todas las issues abiertas de la comunidad. La sección
presenta como máximo `max_primeras_issues`, actualmente 5.

El filtro de proyectos no se aplica a esta búsqueda independiente: excluir
un repositorio de las cifras no implica excluir sus issues de ese resultado.

## Actualización, disponibilidad y límites

El workflow configura una ejecución diaria a las 06:00 UTC y permite
ejecución manual mediante `workflow_dispatch`. No hay actualización en
tiempo real. El proceso usa `GITHUB_TOKEN` si está disponible y reemplaza
los bloques automáticos de ambos README, escribiendo solo si cambia el texto.

Si se propaga una excepción al obtener repositorios o aportes, se aborta
la obtención de datos. Las excepciones de lenguajes o primeras issues
permiten degradación segura:
se omite la actualización del bloque afectado, que puede conservar datos
de una ejecución anterior. Por eso las secciones no siempre representan
consultas completadas al mismo instante.

Una excepción propagada no equivale a una respuesta vacía. Si la capa de
consultas agota sus reintentos de timeout y devuelve `None`, las funciones
consumidoras pueden terminar la paginación o producir datos vacíos sin
lanzar una excepción. En ese caso, las cifras pueden reflejar resultados
parciales o vacíos; el valor cero no demuestra por sí solo ausencia de actividad.

Los cambios de configuración o de las reglas del código pueden modificar
los resultados aunque no haya actividad nueva. Para comparar períodos,
deben conservarse la revisión del código, la configuración y la fecha
de cada medición.
