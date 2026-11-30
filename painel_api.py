from pathlib import Path

import requests
from flask import Flask, Response, jsonify

app = Flask(__name__)
CERTIFICADO = Path(__file__).with_name("cert-local.crt")

PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Demonstração de APIs</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #f3f5fa; color: #202949; font: 1rem system-ui, sans-serif; }
  main { max-width: 56rem; margin: auto; padding: 3rem 1rem; }
  h1 { font-size: clamp(1.8rem, 6vw, 2.7rem); margin: 0 0 .5rem; }
  p { line-height: 1.55; }
  section { margin-top: 1rem; padding: 1.25rem; border-radius: .85rem;
    border: 1px solid #d8ddeb; background: white; }
  h2 { font-size: 1.25rem; margin: 0; }
  button { border: 0; padding: .65rem .9rem; min-height: 44px; border-radius: .45rem;
    color: white; background: #2545a6; font: inherit; font-weight: 600; cursor: pointer; }
  button:focus-visible { outline: 3px solid #264dbf; outline-offset: 3px; }
  button:disabled { opacity: .65; cursor: wait; }
  pre { padding: 1rem; background: #eaf0fb; border-radius: .45rem;
    overflow-wrap: anywhere; white-space: pre-wrap; }
</style>
</head>
<body>
<main>
  <h1>Demonstração de APIs</h1>
  <p>Cursos e alunos · Miguel Fideles Lopes Oliveira</p>
  <section>
    <h2>Minha API chama outra API</h2>
    <p>Minha rota <code>/externo</code> busca cursos e alunos na API de demonstração.</p>
    <button type="button" data-rota="resultado/externo" aria-controls="externo">Consultar outra API</button>
    <pre id="externo" tabindex="0" aria-live="polite" hidden></pre>
  </section>
  <section>
    <h2>Outra API chama a minha</h2>
    <p>A rota <code>/miguel</code> da segunda API busca os dados da minha atividade.</p>
    <button type="button" data-rota="resultado/miguel" aria-controls="miguel">Consultar minha API pela outra</button>
    <pre id="miguel" tabindex="0" aria-live="polite" hidden></pre>
  </section>
</main>
<script>
  for (const botao of document.querySelectorAll("button[data-rota]")) {
    botao.addEventListener("click", async () => {
      const saida = document.getElementById(botao.getAttribute("aria-controls"));
      saida.hidden = false;
      saida.textContent = "Consultando…";
      botao.disabled = true;
      try {
        const resposta = await fetch(botao.dataset.rota, { cache: "no-store" });
        const dados = await resposta.json();
        saida.textContent = "HTTP " + resposta.status + "\\n\\n" + JSON.stringify(dados, null, 2);
      } catch {
        saida.textContent = "Falha ao carregar a resposta. Verifique se o painel está rodando.";
      } finally {
        botao.disabled = false;
      }
    });
  }
</script>
</body>
</html>
"""


@app.get("/")
def inicio():
    return Response(PAGINA, mimetype="text/html")


@app.get("/resultado/<recurso>")
def consultar(recurso):
    if recurso == "externo":
        url = "https://localhost:5000/externo"
        headers = {"Authorization": "Bearer miguel-aula"}
        certificado = str(CERTIFICADO)
    elif recurso == "miguel":
        url = "http://127.0.0.1:5001/miguel"
        headers = {}
        certificado = True
    else:
        return jsonify({"erro": "Rota de demonstração desconhecida"}), 404

    try:
        resposta = requests.get(url, headers=headers, verify=certificado, timeout=12)
        return jsonify(resposta.json()), resposta.status_code
    except (requests.RequestException, ValueError, OSError):
        return jsonify({"erro": "Verifique se app.py e api_demonstracao.py estão rodando."}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
