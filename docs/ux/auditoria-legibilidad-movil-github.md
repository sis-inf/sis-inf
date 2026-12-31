# Auditoría de legibilidad móvil del perfil de GitHub

## 1. Objetivo

Evaluar la estructura de `README.md` y `README.en.md` del repositorio en GitHub, identificando posibles problemas de legibilidad, desbordamiento horizontal y alineación en pantallas de escritorio y dispositivos móviles.

La revisión considera los temas claro y oscuro de GitHub y propone mejoras que mantengan la compatibilidad con su renderizador Markdown y su sanitizador HTML.

## 2. Alcance y metodología

Se revisaron las secciones presentes en ambos archivos:

- Encabezado y selector de idioma.
- Cifras institucionales.
- Información sobre la carrera.
- Carreras disponibles.
- Proyectos.
- Lenguajes.
- Colaboradores y listado completo.

La evaluación se basa en la estructura Markdown y HTML existente y en el comportamiento esperado del renderizador de GitHub. Los posibles desbordamientos se identifican como riesgos de visualización que deben comprobarse en los distintos tamaños de pantalla; no se consideran mediciones realizadas con dispositivos físicos.

## 3. Evaluación por sección

### 3.1. Encabezado

**Elementos encontrados:**
- Banner institucional centrado.
- Imagen adaptable mediante `picture`.
- Selector de idioma alineado a la derecha.

**Evaluación:**
- La imagen utiliza un ancho del 100 %, lo que favorece su adaptación al contenedor.
- El selector de idioma puede necesitar más espacio en pantallas estrechas, aunque su contenido es breve.
- La selección de imágenes según el tema permite ofrecer variantes claras y oscuras.

**Riesgos:** bajos.

**Mejoras propuestas:**
- Mantener el ancho relativo de la imagen.
- Conservar textos alternativos descriptivos.
- Evitar agregar dimensiones fijas que puedan provocar desbordamientos.

### 3.2. Cifras institucionales

**Elementos encontrados:**
- Cinco insignias generadas mediante imágenes de Shields.io.
- Párrafo centrado que contiene las insignias.

**Evaluación:**
- En escritorio, las insignias pueden mostrarse en una misma línea.
- En móvil, el espacio disponible puede provocar saltos de línea.
- El centrado permite conservar una presentación equilibrada cuando las insignias se distribuyen en varias líneas.

**Riesgos:** bajos a medios.

**Mejoras propuestas:**
- Mantener las insignias como imágenes independientes.
- Evitar establecer anchos fijos para el conjunto.
- Conservar los atributos `alt` para que cada cifra sea comprensible sin depender exclusivamente de la imagen.

### 3.3. Información sobre la carrera

**Elementos encontrados:**
- Título de sección.
- Párrafos de contenido histórico.
- Enlace a la investigación institucional.

**Evaluación:**
- El texto utiliza párrafos normales de Markdown, que permiten adaptación natural al ancho disponible.
- No se identifican estructuras tabulares ni elementos que requieran desplazamiento horizontal.

**Riesgos:** bajos.

**Mejoras propuestas:**
- Mantener los párrafos separados.
- Evitar introducir bloques de texto con anchos fijos.
- Conservar los enlaces descriptivos.

### 3.4. Carreras disponibles

**Elementos encontrados:**
- Tabla Markdown de tres columnas.
- Columnas de carrera, descripción y malla curricular.

**Evaluación:**
- En escritorio, las tres columnas permiten presentar la información de manera ordenada.
- En móvil, las descripciones extensas pueden reducir demasiado el espacio disponible para las demás columnas.
- Puede aparecer desplazamiento horizontal al visualizar la tabla en pantallas estrechas.

**Riesgos:** medios.

**Mejoras propuestas:**
- Mantener encabezados breves.
- Evitar agregar columnas innecesarias.
- Considerar dividir la información en bloques de texto con subtítulos si una futura modificación requiere mejorar la lectura móvil.

### 3.5. Proyectos

**Elementos encontrados:**
- Tabla Markdown de siete columnas:
  - Proyecto.
  - Descripción.
  - Lenguaje.
  - Licencia.
  - Estrellas.
  - Forks.
  - Fecha de actualización.

**Evaluación:**
- Es la tabla con mayor riesgo de desbordamiento horizontal.
- Las descripciones largas, especialmente la correspondiente a ChuspaSocial, aumentan el ancho mínimo necesario.
- En móvil, las columnas pueden quedar demasiado comprimidas o requerir desplazamiento horizontal.
- En escritorio, la tabla ofrece una lectura más cómoda debido al espacio disponible.

**Riesgos:** altos en pantallas estrechas.

**Mejoras propuestas:**
- Mantener únicamente los datos necesarios para identificar y comparar los proyectos.
- Acortar las descripciones cuando sea posible sin perder información importante.
- Considerar una presentación alternativa mediante listas o bloques Markdown si se decide priorizar la lectura móvil.
- No utilizar anchos fijos ni estilos CSS personalizados.

### 3.6. Lenguajes

**Elementos encontrados:**
- Insignias de porcentajes.
- Tabla Markdown de dos columnas: lenguaje y porcentaje.

**Evaluación:**
- La tabla tiene una estructura sencilla y requiere poco espacio horizontal.
- Las insignias pueden distribuirse en varias líneas en móvil.
- Los valores numéricos son breves y no representan un riesgo importante de desbordamiento.

**Riesgos:** bajos.

**Mejoras propuestas:**
- Conservar la tabla como alternativa textual a las insignias.
- Mantener encabezados cortos.
- Evitar que la información dependa exclusivamente de las imágenes externas.

### 3.7. Colaboradores

**Elementos encontrados:**
- Tabla HTML de cinco columnas.
- Avatares, nombres de usuario y cantidades de aportes.
- Bloque desplegable `details` con el listado completo.
- Tabla Markdown de cinco columnas dentro del bloque desplegable.

**Evaluación:**
- La tabla HTML utiliza cinco celdas por fila, lo que puede reducir considerablemente el espacio disponible en dispositivos móviles.
- Los nombres de usuario extensos pueden afectar la alineación y el ancho de las celdas.
- Los avatares requieren espacio adicional.
- El listado completo también contiene cinco columnas, por lo que puede necesitar desplazamiento horizontal en pantallas estrechas.
- El elemento `details` permite ocultar inicialmente el listado completo y reducir la longitud visual del perfil.

**Riesgos:** altos en pantallas estrechas.

**Mejoras propuestas:**
- Considerar reducir la cantidad de columnas de la cuadrícula visual en futuras modificaciones.
- Mantener los nombres de usuario y cantidades de aportes legibles.
- Conservar el listado completo dentro de `details` para evitar mostrar toda la información simultáneamente.
- Evaluar una lista Markdown como alternativa para dispositivos móviles.
- Mantener los atributos `alt` de las imágenes.

### 3.8. Cómo participar / Get involved

**Elementos encontrados en ambas versiones:**
- Título de sección.
- Párrafo introductorio con enlaces a las incidencias `good first issue` y a la guía de contribución.
- Bloque de primeras incidencias con una lista y enlaces.
- Enlace para consultar todas las primeras incidencias.

**Evaluación:**
- En escritorio, los párrafos y enlaces se distribuyen con suficiente espacio.
- En móvil, los párrafos se adaptan al ancho disponible.
- Los enlaces largos pueden ocupar varias líneas, pero no deberían exigir un ancho fijo.
- La lista de incidencias mantiene una estructura vertical y resulta adecuada para pantallas estrechas.

**Riesgos:** bajos.

**Mejoras propuestas:**
- Mantener los enlaces descriptivos.
- Evitar cadenas de texto o enlaces innecesariamente largos.
- Conservar la lista Markdown para presentar las incidencias.

### 3.9. Contacto / Contact

**Elementos encontrados en ambas versiones:**
- Título de sección.
- Párrafo introductorio.
- Lista de cuatro elementos: sitio web, Facebook, teléfono y ubicación.

**Evaluación:**
- En escritorio, la lista se presenta de forma ordenada.
- En móvil, los elementos se distribuyen verticalmente y permiten una lectura sencilla.
- El enlace de Facebook y la dirección institucional pueden ocupar más de una línea.
- No se utiliza una tabla ni una estructura de varias columnas.

**Riesgos:** bajos.

**Mejoras propuestas:**
- Mantener la lista Markdown.
- Conservar los nombres descriptivos de los enlaces.
- Permitir que las direcciones y enlaces largos se ajusten naturalmente al ancho disponible.

### 3.10. Pie de página / Footer

**Elementos encontrados en ambas versiones:**
- Separador horizontal.
- Párrafo HTML centrado.
- Texto institucional, referencia a los colaboradores y enlace a la licencia.

**Evaluación:**
- En escritorio, el contenido puede mostrarse en una sola línea.
- En móvil, el texto centrado puede distribuirse en varias líneas.
- La longitud del texto y el enlace final pueden afectar la alineación visual, aunque no se utilizan columnas.
- La presentación depende del comportamiento adaptable del renderizador de GitHub.

**Riesgos:** bajos a medios.

**Mejoras propuestas:**
- Mantener el contenido breve.
- Conservar el enlace a la licencia con texto descriptivo.
- Evitar anchos fijos y estilos CSS personalizados.
- Comprobar que el texto centrado conserve una separación visual adecuada al ocupar varias líneas.

## 4. Evaluación por tema de GitHub

| Elemento | Tema claro | Tema oscuro |
|---|---|---|
| Banner institucional | Utiliza la variante clara configurada | Utiliza la variante oscura configurada |
| Insignias externas | Dependen de los colores de Shields.io | Pueden conservar colores propios de la imagen |
| Texto Markdown | Utiliza los colores del tema | Utiliza los colores del tema |
| Tablas Markdown | Utilizan los estilos nativos de GitHub | Utilizan los estilos nativos de GitHub |
| Tabla HTML | Depende de los estilos aplicados por GitHub | Depende de los estilos aplicados por GitHub |
| Avatares | Imágenes externas | Imágenes externas |

**Observación:** no se recomienda definir colores de fondo o texto manualmente para las tablas, porque podrían reducir el contraste al cambiar entre temas.

## 5. Evaluación por tamaño de pantalla

| Sección | Escritorio | Móvil |
|---|---|---|
| Encabezado | Adecuado | Adecuado, sujeto al ancho de la imagen |
| Cifras | Adecuado | Posibles saltos de línea |
| Información de la carrera | Adecuado | Adecuado |
| Carreras | Adecuado | Posible desplazamiento horizontal |
| Proyectos | Adecuado | Riesgo alto de desplazamiento horizontal |
| Lenguajes | Adecuado | Adecuado |
| Colaboradores | Adecuado | Riesgo alto de compresión y desalineación |
| Listado completo | Adecuado dentro de `details` | Posible desplazamiento horizontal |

## 6. Compatibilidad con GitHub

Las mejoras propuestas deben respetar las capacidades de representación de GitHub.

Se recomienda utilizar:

- Markdown estándar para títulos, párrafos, listas y tablas.
- HTML permitido por GitHub para estructuras como tablas y bloques desplegables.
- Atributos `alt` descriptivos en las imágenes.
- Enlaces Markdown o HTML compatibles.
- Imágenes con dimensiones relativas cuando corresponda.

Se recomienda evitar:

- Etiquetas `style` con CSS personalizado.
- JavaScript.
- Hojas de estilo externas.
- Propiedades CSS como `overflow-x` para intentar controlar el desplazamiento de tablas.
- Estructuras HTML que dependan de estilos no admitidos por el sanitizador de GitHub.

## 7. Recomendaciones generales

1. Priorizar tablas pequeñas cuando la información pueda expresarse de otra manera.
2. Evitar descripciones excesivamente extensas dentro de tablas con muchas columnas.
3. Utilizar listas Markdown como alternativa cuando una tabla resulte difícil de leer en móvil.
4. Mantener el contenido accesible mediante encabezados y textos alternativos.
5. Aprovechar el comportamiento adaptable del renderizador de GitHub en lugar de introducir CSS personalizado.
6. Conservar la coherencia visual entre las versiones española e inglesa.
7. Comprobar los cambios en ambas versiones del README y en los temas claro y oscuro antes de modificar su presentación.

## 8. Conclusión

La estructura general de ambos README utiliza Markdown y HTML que permiten una presentación organizada en GitHub.

Los principales riesgos de legibilidad en dispositivos móviles se concentran en la tabla de proyectos, la tabla de carreras y las estructuras de colaboradores, debido a la cantidad de columnas y a la longitud de algunos contenidos.

La tabla de lenguajes y las secciones de texto presentan un riesgo menor.

Se recomienda priorizar mejoras basadas en Markdown estándar y HTML compatible con GitHub, conservando la información institucional y evitando modificaciones que dependan de CSS o JavaScript no admitidos.

**Alcance de esta auditoría:** análisis estructural del contenido de los dos README. La apariencia final debe comprobarse visualmente en GitHub desde escritorio y móvil, tanto en tema claro como oscuro.
