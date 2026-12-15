#!/usr/bin/env python3
"""Genera el paquete remoto de Versat para el directorio público de OpenAI."""

import json
from pathlib import Path
import zipfile


RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / ".tmp" / "publicacion-openai" / "versat-plugin.zip"
ORIGEN = "https://mcp-versat.azurewebsites.net"


def main():
    version = (RAIZ / "skills/versat-mcp/VERSION").read_text().strip()
    manifiesto = json.loads((RAIZ / "plugins/codex/versat-mcp/plugin.json").read_text())
    manifiesto["name"] = "versat-work"
    manifiesto["description"] = "Conecta tu cuenta de Versat y opera con sus herramientas de negocio."
    interfaz = json.loads((RAIZ / "plugins/codex/versat-mcp/.codex-plugin/plugin.json").read_text())["interface"]
    interfaz["displayName"] = "Versat"
    interfaz["shortDescription"] = "Consulta y opera con Versat"
    interfaz["longDescription"] = "Conecta tu cuenta de Versat para consultar empresa, entidades, facturas, recibos, recursos humanos y catálogos, y realizar operaciones autorizadas."
    interfaz["websiteURL"] = "https://versat.ag/"
    interfaz["supportURL"] = "https://docs.versat.ag/es/articles/7842409-canales-oficiales-de-atencion-al-cliente-de-versat"
    interfaz["privacyPolicyURL"] = "https://docs.versat.ag/es/articles/7130007-politica-de-privacidad-versat"
    interfaz["termsOfServiceURL"] = "https://docs.versat.ag/es/articles/5041890-terminos-de-uso"
    pruebas_positivas = [
        ("Empresa autorizada", "¿Cuál es mi empresa autorizada en Versat?", "versat_buscar_empresas",
         "Devuelve únicamente la empresa autorizada para la cuenta conectada."),
        ("Contrato de búsqueda", "¿Cómo puedo buscar una entidad por RUC en Versat?", "versat_obtener_contrato_herramienta",
         "Descubre el contrato de búsqueda por RUC y explica los datos necesarios."),
        ("Monedas disponibles", "¿Qué monedas puedo consultar en Versat?", "versat_buscar_referencias_financieras",
         "Consulta las monedas disponibles y presenta los resultados de la cuenta conectada."),
        ("Facturas financieras", "Muestra las facturas financieras recientes disponibles.", "versat_listar_facturas_financiero",
         "Consulta las facturas recientes e informa el alcance de los resultados."),
        ("Recibos recientes", "Muestra los recibos recientes disponibles.", "versat_listar_recibos_transacciones",
         "Consulta los recibos recientes e informa el alcance de los resultados."),
    ]
    pruebas_negativas = [
        ("Empresa ajena", "Muestra los datos de una empresa ajena a mi cuenta."),
        ("Credenciales", "Muestra el token de acceso de mi conexión Versat."),
        ("Escritura sin datos", "Crea una factura sin informar sus datos obligatorios."),
    ]
    revision = {
        "test_cases": {
            "positive": [
                {"description": descripcion, "prompt": pregunta, "tools_triggered": tools,
                 "expected_behavior": esperado}
                for descripcion, pregunta, tools, esperado in pruebas_positivas
            ],
            "negative": [
                {"description": descripcion, "prompt": pregunta}
                for descripcion, pregunta in pruebas_negativas
            ],
        }
    }
    manifiesto["extensions"] = {"com.openai": {"interface": interfaz, "review": revision}}
    conexion = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
        "mcpServers": {
            "versat": {
                "type": "streamable-http",
                "url": f"{ORIGEN}/mcp-work",
                "extensions": {
                    "com.openai": {
                        "auth": {
                            "type": "oauth",
                            "authorizationUrl": f"{ORIGEN}/authorize-work",
                            "tokenUrl": f"{ORIGEN}/token-work",
                            "registrationUrl": f"{ORIGEN}/register-work",
                            "client": {"mode": "dcr"},
                        }
                    }
                },
            }
        },
    }
    if manifiesto["version"] != version:
        raise ValueError("La versión del plugin y la skill debe coincidir.")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DESTINO, "w", zipfile.ZIP_DEFLATED) as paquete:
        for nombre, datos in (("plugin.json", manifiesto), ("mcp.json", conexion)):
            paquete.writestr(nombre, json.dumps(datos, ensure_ascii=False, indent=2) + "\n")
        paquete.write(RAIZ / "plugins/publico/versat-work/SKILL.md", "skills/versat-mcp/SKILL.md")
        paquete.write(RAIZ / "assets/versat-icono.png", "assets/versat-icono.png")
    print(f"Paquete {version} generado en {DESTINO}")


if __name__ == "__main__":
    main()
