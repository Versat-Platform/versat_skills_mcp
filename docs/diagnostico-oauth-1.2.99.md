# Diagnóstico de OAuth en Versat 1.2.99

Pruebas del 15 de diciembre de 2026 en ChatGPT para macOS con Codex CLI 0.177.4. Se mantuvieron el nombre de servidor `versat` y la ruta `/mcp`. El paquete probado corresponde a la revisión `79d22f9`.

## Comprobar la sesión local

Con una sesión ya autenticada en la aplicación, comparar el estado de Versat en dos procesos nuevos del mismo perfil. El segundo comando activa la opción solo para esa ejecución.

```sh
codex mcp list
codex --enable secret_auth_storage mcp list
```

En el perfil probado, el primer proceso indicó `not_logged_in` y la inicialización devolvió `Auth required`. El segundo reconoció OAuth. Se guardó la preferencia en ese perfil con `codex features enable secret_auth_storage`. Un proceso nuevo sin opciones adicionales recuperó las dos herramientas sin iniciar sesión otra vez.

Esta preferencia afecta al perfil de Codex y puede afectar a otras conexiones. El plugin no la modifica. Evite compartir la salida completa de los comandos o archivos de configuración.

## Resultados y alcance

| Prueba | Resultado |
| --- | --- |
| Codex en la aplicación | Se anunciaron `search` y `execute`. La búsqueda del contrato OX01 devolvió `versat_buscar_empresas`. |
| Proceso local con `X-Versat-Mcp-Catalogo` fijado temporalmente en `work-v1` | El servidor anunció 136 herramientas con la misma sesión OAuth. |
| Proceso local con la configuración del plugin | El servidor volvió a anunciar `search` y `execute`. |
| Conversación nueva de Work en la aplicación | La skill estaba disponible. El catálogo de la sesión no contenía herramientas de Versat. |

La prueba con encabezado explícito solo verifica la respuesta del servidor. Sigue pendiente comprobar que Work inicialice la conexión y seleccione el catálogo compacto automáticamente. Para aceptar el cambio, verificar en una conversación nueva de Work que se pueda obtener el contrato de `versat_buscar_empresas` y repetir la búsqueda de OX01 en Codex sin volver a iniciar sesión.
