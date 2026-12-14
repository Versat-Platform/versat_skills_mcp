---
name: versat-mcp
description: "Consultar, preparar y operar registros en Versat. Incluye rutas directas para sugerir datos desde el historial de facturas y recibos AF51."
---

# Versat MCP

## Perfil Code Mode

El perfil predeterminado de MCP Versat publica `search` y `execute` en HTTP y stdio. Use `search` para descubrir operaciones o consultar sus contratos cuando sea necesario. Busque por tarea, recurso o nombre exacto. Siga las señales de alcance, selección y detención de la respuesta.

En la versión 1, use `execute` para las dos lecturas del piloto. En la versión 2, use `consultar` para una operación o `componer` para combinar lecturas. Pase los datos como objeto `entrada`.

Para consultar solo una entidad por RUC en la versión 2, llame directamente a `execute` con `modo=consultar`, `operacion=versat_buscar_entidades_por_ruc` y `entrada={ruc: texto}`. Use el nombre del candidato único con alcance completo. Para combinar con recibos, busque primero el flujo de recibos por RUC.

Para una escritura habilitada y solicitada por el usuario, use `execute` con `modo=escribir`, la operación y los argumentos del contrato. La sesión MCP autenticada determina el acceso y la empresa. Ante una escritura incierta, conserve los identificadores confirmados y concilie el estado.

Para crear una factura financiera simple con una clasificación, use la operación `registrar_factura_financiera` si el perfil la ofrece: con `versionContrato=2`, `modo=escribir` y `entrada` que contenga `cabecera` y `clasificacion`. Si necesita el contrato, búsquelo una sola vez por ese nombre exacto. La operación prepara y registra el borrador solo si los datos están completos y no hay elecciones; si devuelve pendientes o alternativas, deténgase y resuélvalos. El servidor no solicita una aprobación adicional ni aplica la factura; el cliente puede aplicar su propia política. Si la operación no está disponible, use el flujo de preparación y alta que publique el servidor. No repita un alta parcial o incierta.

## Preparar con historial

Para sugerir datos faltantes en AF31, AI71, AG91 o AF51, llame directamente a `versat_preparar_registro` si está visible y el borrador ya tiene el contexto requerido. Envíe el recurso y los JSON parciales de cabecera y detalles como texto en `cabeceraJson` y `detallesJson`. Conserve `detalle`, `cuerpo` y `subdetalles`. Para AF51 envíe la entidad del recibo y todos los detalles `Financ_factura` juntos, cada uno con su propia entidad y operación de documento. Caja usa Entrada/Salida y moneda. Use las sugerencias verificadas y sus documentos fuente para responder. La preparación es de solo lectura.

## Elegir la herramienta

Identifique la acción y el recurso solicitados. Distinga consultar, buscar un identificador, crear una cabecera o un documento completo, corregir un registro y cambiar su estado. Si la solicitud combina etapas, resuelva cada una por separado. Para consultas y preparación use herramientas de solo lectura.

Si la herramienta visible corresponde a la tarea y conoce sus argumentos, llámela directamente. Use `versat_obtener_guia_uso` con `tarea` cuando necesite encontrar o distinguir rutas. Describa el objetivo sin incluir nombres de personas, documentos ni credenciales. Use el nombre exacto devuelto y compruebe que está disponible.

Si falta la guía, el argumento `tarea` o la herramienta sugerida, revise las herramientas visibles o use el descubrimiento del cliente. Consulte `versat_obtener_contrato_herramienta` cuando falten datos del contrato para construir la llamada. Si no hay una ruta visible, indique que la consulta no se ejecutó.

## Consultar y resolver referencias

- **Entidades por nombre:** use `versat_listar_entidades` con `nombre` y `vistaResumida=true`. Si falta el listado, use `versat_consultar_entidad` con `consulta=resumen`, `filtroCampo=Descripcion_cb` y el nombre en `filtroValor`. Si hay varias coincidencias o `requiereSeleccion=true`, pida confirmar el candidato antes de abrir su ficha.
- **Entidades por RUC:** use `versat_buscar_entidades_por_ruc` con el RUC textual tal como fue informado. Si se confirma un candidato, consulte su ficha por `id`. Un número de RUC y un identificador interno de RUC son campos distintos.
- **Catálogos:** prefiera el buscador específico de la operación para resolver cuentas, tipos de documento, productos y otras referencias. Si la guía devuelve un resolutor y un `catalogo`, obtenga el contrato con `nombre` y `catalogo`, y envíe ese selector junto con el objeto `criterios`. Use el catálogo que corresponda al documento y verifique las coincidencias antes de elegir. Cuando una respuesta incluya `rutasSeguimiento`, use el nombre publicado y su selector para la consulta correspondiente.
- **Resultados paginados:** revise el alcance y la continuación. Si necesita seguir buscando, conserve los filtros y el tamaño y envíe la página y la variante que correspondan. Una muestra vacía o incompleta no demuestra que el registro no exista.

## Registrar una factura financiera simple

Si la guía devuelve un `flujo` para el alta financiera, siga sus pasos en orden. Con ambas herramientas visibles, use `versat_preparar_factura_financiero` para verificar las referencias del comprobante, incluyendo el RUC cuando exista, y `versat_agregar_factura_completa_financiero` para registrar el borrador. La preparación recorre las páginas necesarias dentro de la misma llamada. Si falta clasificación, la preparación puede proponer la cuenta, la actividad y los centros juntos desde facturas aplicadas compatibles. La tributación mostrada como antecedente pertenece a esa factura. Resuelva la del comprobante nuevo con sus propios datos y las reglas vigentes. Use los `argumentosAlta` listos o los de la propuesta verificada que se elija. Si están completos, envíelos directamente al alta y omita las consultas adicionales de contrato. Solo sincronice la skill si el usuario lo solicita. Con el id confirmado informe el borrador sin buscarlo en el listado.

## Ejecutar escrituras solicitadas

Para registrar y aplicar una factura AF31, AI71 o AG91, envíe `validarParaAplicar=true` en el alta completa. También puede usar esta opción en `versat_preparar_registro` para revisar sin escribir. Corrija todos los pendientes devueltos en una sola revisión. Si falta una cuenta habilitada, revise la combinación de moneda y operación antes del alta. Use el id confirmado únicamente después de completar la factura y sus detalles.

Compruebe el contrato, los campos obligatorios y las consultas auxiliares. Si el contrato se obtiene omitiendo el argumento de datos, hágalo solo cuando la propia herramienta documente ese comportamiento. Para una familia, obtenga el contrato con el nombre de la familia y la `accion` exacta. Envíe `accion` y el objeto `argumentos` con los nombres y tipos del contrato. Un parámetro de texto JSON se envía como texto y un parámetro de objeto se envía como objeto.

Resuelva referencias con las consultas disponibles y confirme en la conversación los datos o acciones que lo requieran. Use la conexión vigente. Si falta un requisito necesario, pida el dato o explique el impedimento antes de escribir. Conserve los identificadores de las etapas confirmadas. Si recibió un resultado parcial o incierto, concilie el estado antes de seguir y evite reenviar la escritura. En recursos con `Status`, los registros en `Borrador` no aparecen en búsquedas ni listados, incluso filtrando por id o por `Status=Borrador`. Una consulta vacía no demuestra inexistencia. No aplique un documento para hacerlo visible.

Edite los borradores por el id confirmado en el alta. Envíe solo campos editables y omita Status. Para detalles use el id del detalle y el vínculo exigido por el contrato. Compruebe las referencias antes de escribir. En AI11 envíe Vendedor_id solo con un vendedor activo. En AR11 y AR51 Versat valida el estado al guardar. No invente saldos, contratos ni fechas. Si falta contexto para validar una referencia o un padre, deténgase sin repetir el alta. Concilie toda respuesta incierta antes de continuar.

## Interpretar el resultado

Si el servidor indica falta de acceso, detención, validación, espera o resultado incierto, siga esa señal. El fallback por herramientas ausentes aplica antes de una llamada y nunca sustituye una validación o un rechazo. Si OAuth necesita renovar, use la conexión vigente. Si el cliente vuelve a pedir autorización, indique al usuario autorizar esa misma conexión en el cliente. Nunca solicite credenciales en la conversación. Informe el resultado en términos de negocio y muestre identificadores solo cuando ayuden a distinguir o verificar registros.
