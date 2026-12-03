---
name: versat-mcp
description: "Consultar y operar datos de Versat mediante sus herramientas MCP. Ayuda a elegir la herramienta, interpretar su contrato y continuar si el catálogo visible está incompleto."
---

# Versat MCP

## Elegir la herramienta

Identifique la acción y el recurso solicitados. Distinga consultar, buscar un identificador, crear una cabecera o un documento completo, corregir un registro y cambiar su estado. Si la solicitud combina etapas, resuelva cada una por separado. Para consultas y preparación use herramientas de solo lectura.

Si está disponible, llame a `versat_obtener_guia_uso` con `tarea`, por ejemplo «buscar una entidad por nombre» o «consultar las cuentas válidas para una factura financiera». Describa el objetivo sin incluir nombres de personas, documentos ni credenciales. Use el nombre exacto devuelto y compruebe que la herramienta está disponible en la sesión.

Si falta la guía, el argumento `tarea` o la herramienta sugerida, use el descubrimiento que el cliente realmente ofrezca y revise las descripciones y los parámetros de las herramientas visibles. Una descripción breve puede omitir un ejemplo. Si dispone de `versat_obtener_contrato_herramienta`, consulte el contrato completo. Si no hay una ruta pertinente y visible, diga que la consulta no se ejecutó.

## Consultar y resolver referencias

- **Entidades por nombre:** use `versat_listar_entidades` con `nombre` y `vistaResumida=true`. Si falta el listado, use `versat_consultar_entidad` con `consulta=resumen`, `filtroCampo=Descripcion_cb` y el nombre en `filtroValor`. Si hay varias coincidencias o `requiereSeleccion=true`, pida confirmar el candidato antes de abrir su ficha.
- **Entidades por RUC:** use `versat_buscar_entidades_por_ruc` con el RUC textual tal como fue informado. Si se confirma un candidato, consulte su ficha por `id`. Un número de RUC y un identificador interno de RUC son campos distintos.
- **Catálogos:** prefiera el buscador específico de la operación para resolver cuentas, tipos de documento, productos y otras referencias. Si la guía devuelve un resolutor y un `catalogo`, obtenga el contrato con `nombre` y `catalogo`, y envíe ese selector junto con el objeto `criterios`. Use el catálogo que corresponda al documento y verifique las coincidencias antes de elegir.
- **Resultados paginados:** revise el alcance y la continuación. Si necesita seguir buscando, conserve los filtros y el tamaño y envíe la página y la variante que correspondan. Una muestra vacía o incompleta no demuestra que el registro no exista.

## Ejecutar escrituras solicitadas

Compruebe el contrato, los campos obligatorios y las consultas auxiliares. Si el contrato se obtiene omitiendo el argumento de datos, hágalo solo cuando la propia herramienta documente ese comportamiento. Para una familia, obtenga el contrato con el nombre de la familia y la `accion` exacta. Envíe `accion` y el objeto `argumentos` con los nombres y tipos del contrato. Un parámetro de texto JSON se envía como texto y un parámetro de objeto se envía como objeto.

Resuelva referencias con las consultas disponibles y confirme en la conversación los datos o acciones que lo requieran. Use la conexión vigente. Si falta un requisito necesario, pida el dato o explique el impedimento antes de escribir. Conserve los identificadores de las etapas confirmadas. Si recibió un resultado parcial o incierto, concilie el estado antes de seguir y evite reenviar la escritura. En recursos con estado, un borrador puede quedar fuera de las consultas hasta que se aplique.

## Interpretar el resultado

Si el servidor indica falta de acceso, detención, validación, espera o resultado incierto, siga esa señal. El fallback por herramientas ausentes aplica antes de una llamada y nunca sustituye una validación o un rechazo. Si OAuth necesita renovar, use la conexión vigente. Si el cliente vuelve a pedir autorización, indique al usuario autorizar esa misma conexión en el cliente. Nunca solicite credenciales en la conversación. Informe el resultado en términos de negocio y muestre identificadores solo cuando ayuden a distinguir o verificar registros.
