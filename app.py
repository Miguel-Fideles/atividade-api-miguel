import argparse
import os
from hmac import compare_digest
from pathlib import Path

import requests
from flask import Flask, jsonify, request
from werkzeug.serving import make_ssl_devcert

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
CERTIFICADO = BASE_DIR / "cert-local.crt"
CHAVE = BASE_DIR / "cert-local.key"
TOKEN = os.getenv("API_TOKEN", "miguel-aula")

# Por padrão, aponta para a segunda API do exercício.
API_EXTERNA_URL = os.getenv("API_EXTERNA_URL", "http://127.0.0.1:5001").rstrip("/")
API_EXTERNA_TOKEN = os.getenv("API_EXTERNA_TOKEN", "")
API_EXTERNA_CA = os.getenv("API_EXTERNA_CA") or True

cursos = [
    {"id": 1, "nome": "Python Basico", "carga_horaria": 40},
    {"id": 2, "nome": "Desenvolvimento Web", "carga_horaria": 60},
    {"id": 3, "nome": "Banco de Dados", "carga_horaria": 40}
]

alunos = [
    {"id": 1, "nome": "Miguel", "turma": "ADS"},
    {"id": 2, "nome": "Carlos", "turma": "ADS"},
    {"id": 3, "nome": "Vitorio", "turma": "DSM"}
]

@app.before_request
def validar_token():
    esquema, _, token_recebido = request.headers.get("Authorization", "").partition(" ")
    if esquema.lower() != "bearer" or not compare_digest(
        token_recebido.encode("utf-8"), TOKEN.encode("utf-8")
    ):
        return (
            jsonify({"erro": "Informe um token Bearer válido"}),
            401,
            {"WWW-Authenticate": "Bearer"},
        )


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({"mensagem": "API funcionando!"})

@app.route("/cursos", methods=["GET"])
def listar_cursos():
    return jsonify(cursos)

@app.route("/cursos/<int:id_curso>", methods=["GET"])
def buscar_curso(id_curso):
    for curso in cursos:
        if curso["id"] == id_curso:
            return jsonify(curso)
    return jsonify({"erro": "Curso nao encontrado"}), 404

@app.route("/alunos", methods=["GET"])
def listar_alunos():
    return jsonify(alunos)

@app.route("/alunos/<int:id_aluno>", methods=["GET"])
def buscar_aluno(id_aluno):
    for aluno in alunos:
        if aluno["id"] == id_aluno:
            return jsonify(aluno)
    return jsonify({"erro": "Aluno nao encontrado"}), 404

def buscar_listas(url_base, token="", certificado=True):
    """Busca cursos e alunos em outro servidor, por HTTP."""
    headers = {"Accept": "application/json", "ngrok-skip-browser-warning": "true"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    resultado = {"origem": url_base}
    for recurso in ("cursos", "alunos"):
        resposta = requests.get(
            f"{url_base}/{recurso}",
            headers=headers,
            timeout=5,
            verify=certificado,
            allow_redirects=False,
        )
        resposta.raise_for_status()
        if resposta.status_code != 200:
            raise ValueError(f"/{recurso} respondeu HTTP {resposta.status_code}")

        dados = resposta.json()
        if not isinstance(dados, list):
            raise ValueError(f"/{recurso} deveria retornar uma lista JSON")
        resultado[recurso] = dados
    return resultado


@app.get("/externo")
def consultar_api_externa():
    try:
        return jsonify(buscar_listas(API_EXTERNA_URL, API_EXTERNA_TOKEN, API_EXTERNA_CA))
    except (requests.RequestException, ValueError, OSError) as erro:
        app.logger.warning("Falha na consulta externa: %s", erro)
        return jsonify({"erro": "Falha ao consultar cursos ou alunos da API externa"}), 502


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="API de cursos e alunos do Miguel")
    parser.add_argument("--http", action="store_true", help="Inicia sem TLS")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    ssl_context = None
    if not args.http:
        if not CERTIFICADO.exists() or not CHAVE.exists():
            make_ssl_devcert(str(BASE_DIR / "cert-local"), host="localhost")
        ssl_context = (str(CERTIFICADO), str(CHAVE))

    app.run(host=args.host, port=args.port, ssl_context=ssl_context)
