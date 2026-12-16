"""
Para testar o site no teu computador antes de o publicar.

1. Cria um ficheiro .env nesta pasta com: GROQ_API_KEY=a_tua_chave
2. No terminal, nesta pasta: pip install groq python-dotenv
3. Corre: python3 servidor_local.py
4. Abre no browser: http://localhost:8000
"""

import importlib.util
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from dotenv import load_dotenv

PASTA = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(PASTA, ".env"))

# Carrega a mesma função que corre na Vercel (api/chat.py)
spec = importlib.util.spec_from_file_location("chat", os.path.join(PASTA, "api", "chat.py"))
chat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chat)


class Local(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PASTA, **kwargs)

    def do_GET(self):
        # Não deixar ver ficheiros privados pelo browser
        if self.path.startswith(("/.env", "/api/")):
            self.send_error(404)
            return
        super().do_GET()

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return
        tamanho = int(self.headers.get("Content-Length", 0))
        dados = json.loads(self.rfile.read(tamanho) or b"{}")
        codigo, corpo = chat.responder(dados, "local")
        resposta = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(resposta)))
        self.end_headers()
        self.wfile.write(resposta)


if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY"):
        print("Atenção: não encontrei GROQ_API_KEY no ficheiro .env")
    print("Site a correr em http://localhost:8000  (Ctrl+C para parar)")
    ThreadingHTTPServer(("localhost", 8000), Local).serve_forever()
