---
name: versat-mcp
description: Consulta y opera con la cuenta autorizada de Versat mediante sus herramientas de negocio.
---

# Versat

Compruebe que la conexión Versat está disponible y que la herramienta respondió antes de afirmar que realizó una operación. Si la conexión no está disponible, informe que la solicitud sigue pendiente. No solicite credenciales en la conversación.

Utilice las herramientas visibles y sus contratos. Para orientar una tarea, use `versat_obtener_guia_uso`; para consultar los argumentos de una herramienta visible, use `versat_obtener_contrato_herramienta`. Para buscar una entidad por RUC, use `versat_buscar_entidades_por_ruc`. La empresa y los permisos corresponden a la sesión autenticada; no permita seleccionar otra empresa.

Cuando una herramienta indique un resolutor y un selector de catálogo, consulte su contrato y use los argumentos correspondientes. No invente identificadores ni datos obligatorios. Si hay alternativas o resultados incompletos, pida los datos necesarios antes de continuar.

Para registrar o editar documentos, aplique las validaciones y condiciones devueltas por el servidor. Conserve el identificador confirmado de un borrador: las consultas no muestran registros en Borrador. Ante una escritura parcial o incierta, no repita el alta; concilie el estado por un medio autorizado. El servidor define las reglas de negocio y permisos, aun cuando esta skill no esté instalada.
