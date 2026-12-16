"""Gestor Financeiro Pessoal — servidor HTTP (somente biblioteca padrão).

Serve os arquivos de static/ na raiz e uma API JSON em /api.
Execute com:  python3 app.py
"""

import json
import math
import mimetypes
import re
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import database as db

HOST, PORTA = "127.0.0.1", 8000
STATIC_DIR = (Path(__file__).parent / "static").resolve()
ROTA_ITEM = re.compile(r"^/api/transacoes/(\d+)$")


def validar_transacao(dados):
    """Retorna (transacao, erros) a partir do JSON recebido."""
    descricao = str(dados.get("descricao", "")).strip()
    categoria = str(dados.get("categoria", "")).strip() or "Outros"
    tipo = dados.get("tipo")
    data_str = dados.get("data") or date.today().isoformat()
    valor = None

    erros = []
    if not descricao:
        erros.append("Descrição é obrigatória.")
    if tipo not in db.TIPOS_VALIDOS:
        erros.append("Tipo deve ser 'receita' ou 'despesa'.")
    try:
        valor = round(float(dados.get("valor")), 2)
        if not (math.isfinite(valor) and valor > 0):
            raise ValueError
    except (TypeError, ValueError):
        erros.append("Valor deve ser um número maior que zero.")
    try:
        date.fromisoformat(data_str)
    except (TypeError, ValueError):
        erros.append("Data inválida (use AAAA-MM-DD).")

    return (descricao, valor, tipo, categoria, data_str), erros


class Handler(BaseHTTPRequestHandler):
    # ---------- utilitários ----------
    def _json(self, status, corpo=None):
        dados = b"" if corpo is None else json.dumps(corpo, ensure_ascii=False).encode()
        self.send_response(status)
        if corpo is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _arquivo(self, caminho_relativo):
        alvo = (STATIC_DIR / caminho_relativo).resolve()
        if not alvo.is_relative_to(STATIC_DIR) or not alvo.is_file():
            return self._json(404, {"erros": ["Não encontrado."]})
        tipo = mimetypes.guess_type(alvo.name)[0] or "application/octet-stream"
        conteudo = alvo.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8" if tipo.startswith("text/") or tipo.endswith("javascript") else tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.end_headers()
        self.wfile.write(conteudo)

    def _mes(self, url):
        return parse_qs(url.query).get("mes", [None])[0]

    # ---------- rotas ----------
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            return self._arquivo("index.html")
        if url.path == "/api/transacoes":
            return self._json(200, db.listar(self._mes(url)))
        if url.path == "/api/resumo":
            return self._json(200, db.resumo(self._mes(url)))
        if url.path.startswith("/api/"):
            return self._json(404, {"erros": ["Rota não encontrada."]})
        self._arquivo(url.path.lstrip("/"))

    def do_POST(self):
        if urlparse(self.path).path != "/api/transacoes":
            return self._json(404, {"erros": ["Rota não encontrada."]})
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
            if not isinstance(dados, dict):
                raise ValueError
        except ValueError:
            return self._json(400, {"erros": ["JSON inválido."]})

        transacao, erros = validar_transacao(dados)
        if erros:
            return self._json(400, {"erros": erros})
        self._json(201, {"id": db.adicionar(*transacao)})

    def do_DELETE(self):
        m = ROTA_ITEM.match(urlparse(self.path).path)
        if not m:
            return self._json(404, {"erros": ["Rota não encontrada."]})
        if db.remover(int(m.group(1))):
            return self._json(204)
        self._json(404, {"erros": ["Transação não encontrada."]})


def main():
    db.inicializar()
    servidor = ThreadingHTTPServer((HOST, PORTA), Handler)
    print(f"Gestor Financeiro rodando em http://{HOST}:{PORTA}  (Ctrl+C para sair)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando.")


if __name__ == "__main__":
    main()
