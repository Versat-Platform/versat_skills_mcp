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
    interfaz = json.loads((RAIZ / "plugins/codex/versat-mcp/.codex-plugin/plugin.json").read_text())["interface"]
    interfaz["displayName"] = "Versat MCP"
    manifiesto["extensions"] = {"com.openai": {"interface": interfaz}}
    conexion = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
        "mcpServers": {
            "versat": {
                "type": "streamable-http",
                "url": f"{ORIGEN}/mcp",
                "extensions": {
                    "com.openai": {
                        "auth": {
                            "type": "oauth",
                            "authorizationUrl": f"{ORIGEN}/authorize",
                            "tokenUrl": f"{ORIGEN}/token",
                            "registrationUrl": f"{ORIGEN}/register",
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
        for archivo in sorted((RAIZ / "skills/versat-mcp").rglob("*")):
            if archivo.is_file():
                paquete.write(archivo, archivo.relative_to(RAIZ).as_posix())
        paquete.write(RAIZ / "assets/versat-icono.png", "assets/versat-icono.png")
    print(f"Paquete {version} generado en {DESTINO}")


if __name__ == "__main__":
    main()
