---
name: versat-mcp
description: "Encontrar herramientas del MCP Versat para una tarea de negocio. Usar cuando el usuario quiera consultar u operar datos de Versat."
---

# Versat MCP

Llame a `versat_obtener_guia_uso` con `tarea` para encontrar herramientas de Versat. Describa la acción y el recurso sin incluir datos personales ni credenciales. Use la herramienta y, si se indica, el identificador de acción devueltos. Siga el contrato correspondiente. Si la guía devuelve un selector de catálogo, use el resolutor indicado y consulte su contrato con el mismo selector.

Si el cliente no ofrece la guía, el parámetro `tarea` o una herramienta sugerida, use las herramientas de Versat disponibles en la sesión y el mecanismo de descubrimiento del cliente, si existe. Para una consulta, ejecute solo una herramienta de lectura que resuelva la tarea según su descripción y parámetros. Si no encuentra una herramienta pertinente o no puede comprobar su disponibilidad, diga que la consulta no se ejecutó. Use las señales de acceso, detención, validación y reintento del servidor para decidir cómo responder a un error de una llamada efectuada.

Para una escritura solicitada, use la herramienta de escritura disponible que corresponda. Si su descripción remite a un contrato, obténgalo con `versat_obtener_contrato_herramienta` y resuelva las referencias requeridas con las consultas indicadas. Cuando use una herramienta de familia, pida el contrato con el nombre de la familia y la acción exacta. Resuelva en la conversación las confirmaciones de negocio aplicables y ejecute la acción con la conexión vigente. Nunca solicite credenciales para escribir. Si falta el contrato o una consulta necesaria, informe que no inició la escritura. Respete las confirmaciones, la autorización y el tratamiento de resultados inciertos del servidor.

Para un inventario, use el catálogo nativo del cliente y recorra las páginas que estén disponibles. Si solo pudo comprobar una parte, informe el alcance comprobado.

Si el pedido combina lectura y escritura, busque cada etapa por separado. Si la operación es ambigua, aclare la intención antes de elegir una herramienta.
