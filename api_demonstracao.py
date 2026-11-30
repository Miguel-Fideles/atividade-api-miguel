import os

import requests
from flask import Flask, jsonify

from app import CERTIFICADO, buscar_listas

app = Flask(__name__)
MIGUEL_API_URL = os.getenv("MIGUEL_API_URL", "https://localhost:5000").rstrip("/")
MIGUEL_API_TOKEN = os.getenv("MIGUEL_API_TOKEN", "miguel-aula")


@app.get("/cursos")
def listar_cursos_demo():
    return jsonify([{"id": 101, "nome": "Curso da API de demonstração", "carga_horaria": 30}])


@app.get("/alunos")
def listar_alunos_demo():
    return jsonify([{"id": 201, "nome": "Aluno da API de demonstração", "turma": "DEMO"}])


@app.get("/miguel")
def consultar_api_do_miguel():
    certificado = str(CERTIFICADO) if MIGUEL_API_URL == "https://localhost:5000" else True
    try:
        return jsonify(buscar_listas(MIGUEL_API_URL, MIGUEL_API_TOKEN, certificado))
    except (requests.RequestException, ValueError, OSError) as erro:
        app.logger.warning("Falha na consulta à API do Miguel: %s", erro)
        return jsonify({"erro": "Falha ao consultar a API do Miguel"}), 502


if __name__ == "__main__":
    app.run(port=5001)
