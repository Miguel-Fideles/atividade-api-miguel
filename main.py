import os
import re
from pathlib import Path

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

TOKEN = os.getenv("API_TOKEN", "miguel-aula")
URL_EXTERNA = os.getenv("API_EXTERNA_URL", "").strip().rstrip("/")
TOKEN_EXTERNO = os.getenv("API_EXTERNA_TOKEN", "")

cursos = [
    {"id": 1, "nome": "Python Basico", "carga_horaria": 40},
    {"id": 2, "nome": "Desenvolvimento Web", "carga_horaria": 60},
    {"id": 3, "nome": "Banco de Dados", "carga_horaria": 40},
]

alunos = [
    {"id": 1, "nome": "Miguel", "turma": "ADS"},
    {"id": 2, "nome": "Carlos", "turma": "ADS"},
    {"id": 3, "nome": "Vitorio", "turma": "DSM"},
]


@app.before_request
def validar_token():
    if request.headers.get("Authorization") != f"Bearer {TOKEN}":
        return jsonify({"erro": "Informe um token Bearer valido"}), 401


@app.get("/")
def inicio():
    return jsonify({"mensagem": "API funcionando!"})


@app.get("/cursos")
def listar_cursos():
    return jsonify(cursos)


@app.get("/alunos")
def listar_alunos():
    return jsonify(alunos)


def buscar_por_id(valor, registros, mensagem):
    try:
        if not re.fullmatch(r"[+-]?[0-9]+", valor):
            raise ValueError
        id_registro = int(valor)
    except ValueError:
        return jsonify({"erro": "id invalido"}), 400

    for registro in registros:
        if registro["id"] == id_registro:
            return jsonify(registro)
    return jsonify({"erro": mensagem}), 404


@app.get("/cursos/<id_curso>")
def buscar_curso(id_curso):
    return buscar_por_id(id_curso, cursos, "Curso nao encontrado")


@app.get("/alunos/<id_aluno>")
def buscar_aluno(id_aluno):
    return buscar_por_id(id_aluno, alunos, "Aluno nao encontrado")


def consultar_api_externa(recurso):
    headers = {"Accept": "application/json", "ngrok-skip-browser-warning": "true"}
    if TOKEN_EXTERNO:
        headers["Authorization"] = f"Bearer {TOKEN_EXTERNO}"

    resposta = requests.get(
        f"{URL_EXTERNA}/{recurso}", headers=headers, timeout=5, allow_redirects=False
    )
    resposta.raise_for_status()
    dados = resposta.json()
    if resposta.status_code != 200 or not isinstance(dados, list):
        raise ValueError(f"Resposta invalida em /{recurso}")
    return dados


@app.get("/integracao")
def integrar_dados_externos():
    if not URL_EXTERNA:
        return jsonify({"erro": "Configure API_EXTERNA_URL para consultar outra API"}), 503

    try:
        return jsonify(
            cursos=consultar_api_externa("cursos"),
            alunos=consultar_api_externa("alunos"),
        )
    except (requests.RequestException, ValueError) as erro:
        app.logger.warning("Falha ao consultar a API externa: %s", erro)
        return jsonify({"erro": "Falha ao consultar a API externa"}), 502


if __name__ == "__main__":
    pasta = Path(__file__).resolve().parent
    app.run(port=5000, ssl_context=(str(pasta / "cert.pem"), str(pasta / "key.pem")))
