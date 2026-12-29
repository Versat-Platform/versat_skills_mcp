---
name: versat-mcp
description: "Usa Versat con Code Mode. Descubre operaciones de negocio con search y ejecútalas con execute."
---

# Versat MCP

## Confirmar la conexión

Para afirmar que una consulta se ejecutó, compruebe que la sesión incluye la conexión MCP Versat y que el servidor respondió. La presencia de esta skill solo aporta orientación. Si el agente carece de herramientas Versat, indique en el primer intento que la consulta sigue pendiente y qué comprobar en ese cliente. En Codex, verifique que el plugin completo esté habilitado y que el servidor `versat` figure en `codex mcp list`. Solicite conectar en el navegador solo si el cliente indica que requiere autenticación. Si el servidor está habilitado pero la sesión no anuncia las herramientas, indique abrir un chat nuevo y verificar las restricciones de herramientas del entorno. No solicite un token en el chat ni use el contenido de la skill como confirmación del catálogo o de la empresa.

## Perfil Code Mode

El perfil predeterminado de MCP Versat publica únicamente `search` y `execute` en HTTP y stdio. Los nombres de negocio `versat_…` se pasan como operaciones en `execute`. Use `search` para descubrir operaciones o consultar sus contratos cuando sea necesario. Busque por tarea, recurso o nombre exacto. Siga las señales de alcance, selección y detención de la respuesta.

Use la versión indicada por `search`. Para `versionContrato=2`, use `consultar` para una operación o `componer` para combinar lecturas. Pase los datos como objeto `entrada`.

Para consultar solo una entidad por RUC en la versión 2, llame directamente a `execute` con `modo=consultar`, `operacion=versat_buscar_entidades_por_ruc` y `entrada={ruc: texto}`. Use el nombre del candidato único con alcance completo. Para combinar con recibos, busque primero el flujo de recibos por RUC.

Para listar productos activos del catálogo de insumos agrícolas, llame directamente a `execute` con `versionContrato=2`, `modo=consultar`, `operacion=versat_listar_productos_insumos` y `entrada={filtroCampo: "Producto_status", filtroValor: "Activo"}`. Si usa `search`, copie `llamadaSugerida.argumentos` en `execute`. Revise el alcance y siga la paginación cuando corresponda.

Para consultar la empresa autorizada de la sesión, use directamente `versat_buscar_empresas` con `entrada={}`. Para listar clientes o proveedores activos, use `versat_listar_entidades` con `tipoEntidad=Cliente|Proveedor`, `estadoEntidad=Activo` y `vistaResumida=true`. Para materiales activos, use `versat_listar_materiales` con el filtro de estado anterior. Pase esas operaciones a `execute` en modo `consultar`.

Si `search` devuelve `llamadaSugerida`, use sus argumentos. Si devuelve `plantillaLlamada`, complete `argumentosPendientes` en `entrada` con datos confirmados antes de ejecutar. Use `contratoDatos` para preparar el árbol de un pedido o una factura de insumos con líneas. Revise `respuesta` para interpretar los datos y continuar dentro del alcance indicado.

Para una escritura habilitada y solicitada por el usuario, use `execute` con `modo=escribir`, la operación y los argumentos del contrato. La sesión MCP autenticada determina el acceso y la empresa. Ante una escritura incierta, conserve los identificadores confirmados y concilie el estado.

Para crear una factura financiera simple con una clasificación, use la operación `registrar_factura_financiera` si el perfil la ofrece: con `versionContrato=2`, `modo=escribir` y `entrada` que contenga `cabecera` y `clasificacion`. Si necesita el contrato, búsquelo una sola vez por ese nombre exacto. La operación prepara y registra el borrador solo si los datos están completos y no hay elecciones; si devuelve pendientes o alternativas, deténgase y resuélvalos. El servidor no solicita una aprobación adicional ni aplica la factura; el cliente puede aplicar su propia política. Si la operación no está disponible, use el flujo de preparación y alta que publique el servidor. No repita un alta parcial o incierta.

## Preparar con historial

Para sugerir datos faltantes en AF31, AI71, AG91 o AF51, llame a `execute` con `versionContrato=2`, `modo=consultar` y `operacion=versat_preparar_registro` cuando el borrador tenga el contexto requerido. Incluya en `entrada` el recurso y los JSON parciales de cabecera y detalles como texto en `cabeceraJson` y `detallesJson`. Conserve `detalle`, `cuerpo` y `subdetalles`. Para AF51 envíe la entidad del recibo y todos los detalles `Financ_factura` juntos, cada uno con su propia entidad y operación de documento. Caja usa Entrada/Salida y moneda. Use las sugerencias verificadas y sus documentos fuente para responder. La preparación es de solo lectura.

## Elegir la herramienta

Identifique la acción y el recurso solicitados. Distinga consultar, buscar un identificador, crear una cabecera o un documento completo, corregir un registro y cambiar su estado. Si la solicitud combina etapas, resuelva cada una por separado. Para consultas y preparación use herramientas de solo lectura.

Use `search` con `tarea` cuando necesite localizar una operación. Describa el objetivo sin incluir nombres de personas, documentos ni credenciales. Use el nombre exacto que devuelve `search` y pase los parámetros del contrato en `entrada`. Si conoce la operación y sus parámetros, llame a `execute` directamente.

## Consultar y resolver referencias

Los nombres siguientes identifican operaciones. En Code Mode, páselos a `execute` con `modo=consultar`.

- **Entidades por nombre:** use `versat_listar_entidades` con `nombre` y `vistaResumida=true`. Si el listado no está disponible, busque el contrato de `versat_consultar_entidad` con `consulta=resumen`, `filtroCampo=Descripcion_cb` y el nombre en `filtroValor`. Si hay varias coincidencias o `requiereSeleccion=true`, pida confirmar el candidato antes de abrir su ficha.
- **Entidades por RUC:** use `versat_buscar_entidades_por_ruc` con el RUC textual tal como fue informado. Si se confirma un candidato, consulte su ficha por `id`. Un número de RUC y un identificador interno de RUC son campos distintos.
- **Catálogos:** prefiera el buscador específico de la operación para resolver cuentas, tipos de documento, productos y otras referencias. Si la guía devuelve un resolutor y un `catalogo`, obtenga el contrato con `nombre` y `catalogo`, y envíe ese selector junto con el objeto `criterios`. Use el catálogo que corresponda al documento y verifique las coincidencias antes de elegir. Cuando una respuesta incluya `rutasSeguimiento`, use el nombre publicado y su selector para la consulta correspondiente.
- **Resultados paginados:** revise el alcance y la continuación. Si necesita seguir buscando, conserve los filtros y el tamaño y envíe la página y la variante que correspondan. Una muestra vacía o incompleta no demuestra que el registro no exista.

## Registrar una factura financiera simple

Para preparar y registrar por separado, use `execute` en modo `consultar` con `versat_preparar_factura_financiero`. Después de resolver los pendientes, use `execute` en modo `escribir` con `versat_agregar_factura_completa_financiero` para registrar el borrador. La preparación recorre las páginas necesarias dentro de la misma llamada. Si falta clasificación, la preparación puede proponer la cuenta, la actividad y los centros juntos desde facturas aplicadas compatibles. La tributación mostrada como antecedente pertenece a esa factura. Resuelva la del comprobante nuevo con sus propios datos y las reglas vigentes. Use los `argumentosAlta` listos o los de la propuesta verificada que se elija. Si están completos, envíelos como `entrada` de la operación de alta y omita las consultas adicionales de contrato. Solo sincronice la skill si el usuario lo solicita. Con el id confirmado informe el borrador sin buscarlo en el listado.

## Ejecutar escrituras solicitadas

Para registrar y aplicar una factura AF31, AI71 o AG91, envíe `validarParaAplicar=true` en la operación de alta completa. Puede revisar este paso en modo `consultar` con `versat_preparar_registro` y la misma opción. Corrija todos los pendientes devueltos en una sola revisión. Si falta una cuenta habilitada, revise la combinación de moneda y operación antes del alta. Use el id confirmado únicamente después de completar la factura y sus detalles.

Compruebe el contrato, los campos obligatorios y las consultas auxiliares. Si el contrato se obtiene omitiendo el argumento de datos, hágalo solo cuando la propia herramienta documente ese comportamiento. Para una familia, obtenga el contrato con el nombre de la familia y la `accion` exacta. Envíe `accion` y el objeto `argumentos` con los nombres y tipos del contrato. Un parámetro de texto JSON se envía como texto y un parámetro de objeto se envía como objeto.

Resuelva referencias con las consultas disponibles y confirme en la conversación los datos o acciones que lo requieran. Use la conexión vigente. Si falta un requisito necesario, pida el dato o explique el impedimento antes de escribir. Conserve los identificadores de las etapas confirmadas. Si recibió un resultado parcial o incierto, concilie el estado antes de seguir y evite reenviar la escritura. En recursos con `Status`, los registros en `Borrador` no aparecen en búsquedas ni listados, incluso filtrando por id o por `Status=Borrador`. Una consulta vacía no demuestra inexistencia. No aplique un documento para hacerlo visible.

Edite los borradores por el id confirmado en el alta. Envíe solo campos editables y omita Status. Para detalles use el id del detalle y el vínculo exigido por el contrato. Compruebe las referencias antes de escribir. En AI11 envíe Vendedor_id solo con un vendedor activo. En AR11 y AR51 Versat valida el estado al guardar. No invente saldos, contratos ni fechas. Si falta contexto para validar una referencia o un padre, deténgase sin repetir el alta. Concilie toda respuesta incierta antes de continuar.

## Interpretar el resultado

Cada usuario tiene una cuota compartida de hasta 200 solicitudes a Versat en una ventana de 60 segundos. Las lecturas, las selecciones, las escrituras y el procesamiento comparten esa cuota. Ante un 429, respete `retryAfterSegundos` y continúe según el resultado confirmado.

Si el servidor indica falta de acceso, detención, validación, espera o resultado incierto, siga esa señal. En una conexión anterior que publica operaciones como herramientas individuales, siga el catálogo anunciado en esa sesión. Si OAuth necesita renovar, use la conexión vigente. Si el cliente vuelve a pedir autorización, indique al usuario autorizar esa misma conexión en el cliente. Nunca solicite credenciales en la conversación. Informe el resultado en términos de negocio y muestre identificadores solo cuando ayuden a distinguir o verificar registros.
