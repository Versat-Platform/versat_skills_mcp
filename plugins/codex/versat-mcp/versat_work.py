"""Adaptador MCP de Work. El cliente local gestiona la sesión OAuth de Versat."""
import json
import signal
import subprocess
import sys
import tempfile
from contextlib import contextmanager

CODEX = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
URL = "https://mcp-versat.azurewebsites.net/mcp"
CONTRATO = "versat_obtener_contrato_herramienta"
VERSIONES = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


class Fallo(Exception):
    def __init__(self, mensaje, codigo=-32603):
        super().__init__(mensaje)
        self.codigo = codigo


def enviar(canal, mensaje):
    canal.write(json.dumps({"jsonrpc": "2.0", **mensaje}, separators=(",", ":")) + "\n")
    canal.flush()


class Sesion:
    def __init__(self, proceso, directorio):
        self.proceso = proceso
        self.directorio = directorio
        self.secuencia = 0
        self.hilo = None
        self.catalogo = {}

    def solicitar(self, metodo, parametros):
        self.secuencia += 1
        enviar(self.proceso.stdin, {"id": self.secuencia, "method": metodo, "params": parametros})
        for linea in self.proceso.stdout:
            respuesta = json.loads(linea)
            if "method" in respuesta:
                if "id" in respuesta:
                    # Nunca aprobar solicitudes interactivas en nombre del usuario.
                    enviar(self.proceso.stdin, {"id": respuesta["id"], "error": {
                        "code": -32601, "message": "Se requiere interacción en Codex."}})
                continue
            if respuesta.get("id") == self.secuencia:
                if "error" in respuesta:
                    raise Fallo("Codex no pudo completar la solicitud de Versat.")
                return respuesta["result"]
        raise Fallo("El cliente local de Versat se cerró.")

    def iniciar(self):
        self.solicitar("initialize", {"clientInfo": {"name": "versat_work", "version": "1.0.0"}})
        enviar(self.proceso.stdin, {"method": "initialized"})

    def listar(self):
        datos = self.solicitar("mcpServerStatus/list", {
            "serverName": "versat", "detail": "toolsAndAuthOnly"})["data"]
        self.catalogo = {}
        if len(datos) != 1 or datos[0]["name"] != "versat" or datos[0].get("authStatus") != "oAuth":
            raise Fallo("La sesión OAuth local de Versat no está disponible.")
        herramientas = datos[0]["tools"]
        if CONTRATO not in herramientas:
            raise Fallo("El catálogo compacto de Versat no está disponible.")
        self.catalogo = {k: v for k, v in herramientas.items()
                         if k.startswith("versat_") and k == v.get("name")}
        return {"tools": list(self.catalogo.values())}

    def llamar(self, parametros):
        nombre = parametros.get("name")
        argumentos = parametros.get("arguments", {})
        if not isinstance(nombre, str) or nombre not in self.catalogo or not isinstance(argumentos, dict):
            raise Fallo("Herramienta o argumentos no válidos.", -32602)
        if not self.hilo:
            hilo = self.solicitar("thread/start", {"cwd": self.directorio, "ephemeral": True})
            self.hilo = hilo["thread"]["id"]
        return self.solicitar("mcpServer/tool/call", {
            "threadId": self.hilo, "server": "versat", "tool": nombre, "arguments": argumentos})


@contextmanager
def cliente():
    # Evita que el proceso hijo vuelva a cargar este adaptador.
    opciones = ['plugins."versat-mcp@versat-platform".enabled=false',
                'mcp_servers.versat.url="' + URL + '"',
                'mcp_servers.versat.http_headers={X-Versat-Mcp-Catalogo="work-v1"}']
    comando = [CODEX] + [x for opcion in opciones for x in ("-c", opcion)] + ["app-server"]
    with tempfile.TemporaryDirectory(prefix="versat-work-") as directorio:
        with subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, cwd=directorio, encoding="utf-8") as proceso:
            try:
                sesion = Sesion(proceso, directorio)
                sesion.iniciar()
                yield sesion
            finally:
                proceso.terminate()
                try:
                    proceso.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proceso.kill()


def atender(sesion, metodo, parametros):
    if metodo == "initialize":
        version = parametros.get("protocolVersion")
        return {"protocolVersion": version if version in VERSIONES else VERSIONES[0],
                "capabilities": {"tools": {}}, "serverInfo": {"name": "versat", "version": "1.2.100"}}
    if metodo == "ping":
        return {}
    if metodo == "tools/list":
        return sesion.listar()
    if metodo == "tools/call":
        return sesion.llamar(parametros)
    raise Fallo("Método no disponible.", -32601)


def interrumpir(*_):
    raise TimeoutError()


def principal():
    signal.signal(signal.SIGALRM, interrumpir)
    with cliente() as sesion:
        for linea in sys.stdin:
            identificador = None
            try:
                mensaje = json.loads(linea)
                if "id" not in mensaje:
                    continue
                identificador = mensaje["id"]
                signal.alarm(90)
                resultado = atender(sesion, mensaje["method"], mensaje.get("params") or {})
                salida = {"result": resultado}
            except Fallo as error:
                salida = {"error": {"code": error.codigo, "message": str(error)}}
            except TimeoutError:
                enviar(sys.stdout, {"id": identificador, "error": {"code": -32603,
                    "message": "Tiempo agotado. Compruebe el resultado antes de repetir la operación."}})
                return
            except (ValueError, TypeError, KeyError, AttributeError, OSError):
                salida = {"error": {"code": -32603, "message": "No se pudo completar la solicitud."}}
            finally:
                signal.alarm(0)
            enviar(sys.stdout, {"id": identificador, **salida})


if __name__ == "__main__":
    principal()
