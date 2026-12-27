# Audiencias y objetivos del perfil institucional SIS-INF

**Fecha de revisión:** 7 de diciembre de 2026

## 1. Objetivo

Definir quiénes visitan el perfil `sis-inf` en GitHub, qué busca cada audiencia en `README.md` y `README.en.md`, y qué indicadores permiten saber si el perfil cumple su función como vitrina pública de la carrera.

Este documento complementa el [diccionario de métricas del perfil](https://github.com/sis-inf/sis-inf/blob/dev/docs/diccionario-metricas-perfil.md), que describe cómo se calculan las cifras, y el [benchmarking de perfiles universitarios](https://github.com/sis-inf/sis-inf/blob/dev/docs/producto/benchmarking-perfiles-universitarios.md), que compara el perfil con otras organizaciones.

## 2. Audiencias

| Audiencia | Quiénes son | Qué busca en el perfil | Acción que queremos provocar |
| --- | --- | --- | --- |
| Postulantes | Bachilleres y personas que evalúan estudiar la carrera | Entender qué es la carrera, qué se hace en ella y si hay actividad real | Contactar a la carrera o postularse |
| Estudiantes | Estudiantes actuales de la carrera | Ver proyectos en los que pueden participar y cómo empezar a contribuir | Abrir su primer issue o pull request |
| Docentes | Docentes y tutores de la carrera | Visibilidad del trabajo de sus estudiantes y facilidad para guiar contribuciones | Proponer proyectos y orientar a estudiantes |
| Empresas | Organizaciones que buscan practicantes, pasantes o talento | Evidencia de habilidades técnicas, lenguajes usados y constancia de trabajo | Contactar a la carrera o a colaboradores |
| Comunidad open source | Personas externas interesadas en contribuir o reutilizar | Proyectos activos, reglas para participar y canales de contacto | Contribuir o reutilizar los proyectos |

### 2.1. Postulantes

Buscan una visión general de la carrera y señales de que es un entorno activo. Les interesan la presentación institucional, las cifras generales y los proyectos destacados. Para quienes no leen español, `README.en.md` debe ofrecer la misma información clave.

### 2.2. Estudiantes

Buscan dónde participar. Necesitan la lista de proyectos, las primeras issues disponibles y la guía de cómo participar. Un estudiante que ve su nombre en la sección de colaboradores recibe además un reconocimiento que refuerza su continuidad.

### 2.3. Docentes

Buscan evidencia del trabajo estudiantil y una forma simple de dirigir a sus estudiantes hacia tareas concretas. Les sirven los proyectos actualizados y los canales de contacto vigentes.

### 2.4. Empresas

Buscan señales verificables: lenguajes utilizados, cantidad de proyectos y personas que aportan. Los datos deben estar actualizados, porque un perfil desactualizado resta credibilidad.

### 2.5. Comunidad open source

Buscan proyectos con actividad reciente y una forma clara de participar. Les importa que las reglas de colaboración y las etiquetas de issues para principiantes estén a la vista.

### 2.6. Propuesta de valor

El perfil `sis-inf` ofrece a cada audiencia una razón concreta para quedarse, explorar y actuar:

| Audiencia | Propuesta de valor |
| --- | --- |
| Postulantes | Ver, con evidencia pública, que la carrera produce software real y que existe una comunidad activa. |
| Estudiantes | Encontrar en un solo lugar proyectos, primeras issues y reconocimiento por sus aportes. |
| Docentes | Contar con una vitrina actualizada del trabajo estudiantil y una vía clara para orientar contribuciones. |
| Empresas | Verificar habilidades técnicas, lenguajes y constancia de trabajo con datos públicos y actualizados. |
| Comunidad open source | Descubrir proyectos activos con reglas claras para participar o reutilizarlos. |

En conjunto, el perfil se presenta como la vitrina pública y verificable de lo que la carrera construye y de cómo se puede participar.

## 3. Mapa de secciones del perfil

| Sección | Objetivo | Audiencias principales | Fuente de datos |
| --- | --- | --- | --- |
| `cifras` | Dar una visión inmediata de la escala y la actividad de la organización | Postulantes, empresas | Cálculo automático: proyectos, estrellas, forks, colaboradores y aportes |
| `proyectos` | Mostrar el trabajo real y orientar hacia dónde participar | Estudiantes, docentes, comunidad open source | Repositorios públicos incluidos, ordenados por último cambio |
| `lenguajes` | Evidenciar las competencias técnicas que se practican en la carrera | Empresas, postulantes | Distribución de bytes por lenguaje en los repositorios incluidos |
| `colaboradores` | Reconocer a quienes aportan y demostrar que existe una comunidad activa | Estudiantes, empresas, docentes | Conteo de aportes (pull requests aceptados y commits directos) |

## 4. KPIs

Los KPIs se **miden cada trimestre** y se **revisan cada semestre**. En la primera medición se registra la línea base y se ajustan las metas con esos valores. Las metas de esta tabla son una propuesta inicial.

### 4.1. Calidad

| KPI | Cómo se mide | Meta propuesta |
| --- | --- | --- |
| Enlaces rotos en `README.md` y `README.en.md` | Revisión de enlaces del perfil al cierre del trimestre | 0 enlaces rotos |
| Paridad entre idiomas | Secciones de `README.md` presentes también en `README.en.md` | 100 % de las secciones |
| Proyectos con descripción | Proporción de repositorios incluidos con descripción en GitHub | 100 % |

### 4.2. Actualidad

| KPI | Cómo se mide | Meta propuesta |
| --- | --- | --- |
| Antigüedad de la última actualización automática | Días desde la última ejecución exitosa del flujo `actualizar-perfil.yml` | 7 días o menos |
| Proyectos con actividad reciente | Repositorios incluidos con cambios en los últimos 90 días | Línea base del primer trimestre y mantener o mejorar |
| Datos de contacto vigentes | Verificación manual de la sección `contacto` | Verificados cada trimestre |

### 4.3. Participación

| KPI | Cómo se mide | Meta propuesta |
| --- | --- | --- |
| Colaboradores | Cifra `Colaboradores` del perfil | Crecimiento respecto al trimestre anterior |
| Aportes | Cifra `Aportes` del perfil | Crecimiento respecto al trimestre anterior |
| Primeras issues disponibles | Issues abiertas con etiqueta `good-first-issue` | Al menos 3 abiertas en todo momento |
| Estrellas y forks | Cifras `Estrellas` y `Forks` del perfil | Crecimiento respecto al trimestre anterior |

## 5. Revisión

Cada semestre se compara la medición de ambos trimestres con las metas, se decide qué KPIs ajustar y se actualiza este documento con la fecha de revisión.

## 6. Limitaciones

- Las cifras del perfil reflejan una consulta del momento y no incluyen tasas de crecimiento. Para comparar trimestres hay que guardar los valores de cada medición.
- Las métricas de participación se calculan sobre los repositorios incluidos en el perfil, no sobre toda la actividad de la organización.
- Las metas son propuestas iniciales y se validan con la línea base.
