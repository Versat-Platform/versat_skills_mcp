import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/codex/versat-mcp"))
import versat_work as work


class AdaptadorWork(unittest.TestCase):
    def setUp(self):
        self.sesion = work.Sesion(None, "/tmp")
        self.servidor = {"name": "versat", "authStatus": "oAuth", "tools": {
            work.CONTRATO: {"name": work.CONTRATO},
            "otra": {"name": "otra"},
            "versat_falsa": {"name": "otra"}}}
        self.sesion.solicitar = Mock(return_value={"data": [self.servidor]})

    def test_solo_catalogo_autenticado(self):
        self.assertEqual(self.sesion.listar()["tools"], [{"name": work.CONTRATO}])
        self.servidor["authStatus"] = "notLoggedIn"
        with self.assertRaises(work.Fallo):
            self.sesion.listar()
        self.assertFalse(self.sesion.catalogo)

    def test_rechaza_catalogo_incorrecto(self):
        self.servidor["tools"] = {"execute": {"name": "execute"}}
        with self.assertRaises(work.Fallo):
            self.sesion.listar()

    def test_limita_destino_y_reutiliza_hilo(self):
        self.sesion.listar()
        for nombre in ("execute", "otra", "versat_falsa"):
            with self.assertRaises(work.Fallo):
                self.sesion.llamar({"name": nombre})
        self.sesion.solicitar.assert_called_once()
        llamada = {"name": work.CONTRATO, "arguments": {"nombre": "versat_buscar_empresas"}}
        self.sesion.solicitar.side_effect = [{"thread": {"id": "uno"}}, {}, {}]
        for _ in range(2):
            self.sesion.llamar(llamada)
            self.sesion.solicitar.assert_called_with("mcpServer/tool/call", {
                "threadId": "uno", "server": "versat", "tool": work.CONTRATO,
                "arguments": llamada["arguments"]})
