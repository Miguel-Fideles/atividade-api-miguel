# Atividade de API com Python e Flask

Miguel Fideles Lopes Oliveira · 4º ADS

A API expõe os cursos e alunos da atividade original em JSON, via HTTPS e com autenticação Bearer. A rota `/integracao` consulta `/cursos` e `/alunos` de outra API e reúne as duas listas em uma resposta. O endereço da outra API é definido ao iniciar a aplicação.

## Rodar no GitHub Codespaces

No repositório, abra **Code → Codespaces → Create codespace on main**. No editor do navegador, abra **Terminal → New Terminal**. Na pasta que contém `main.py`, instale as dependências:

```bash
python3 -m venv /tmp/atividade-api-venv
source /tmp/atividade-api-venv/bin/activate
python -m pip install -r requirements.txt
```

### Testar com qualquer API de cursos e alunos

**Para o professor:** no comando abaixo, substitua apenas o endereço entre aspas pela URL base da API que quiser testar. A configuração vale para essa execução e fica no comando do terminal.

```bash
API_EXTERNA_URL="https://sua-api.exemplo" python main.py
```

Por exemplo, se os endpoints forem `https://sua-api.exemplo/v1/cursos` e `https://sua-api.exemplo/v1/alunos`, informe `https://sua-api.exemplo/v1`. A aplicação acrescenta `/cursos` e `/alunos` e espera uma lista JSON de cada rota.

Se a API externa exigir token Bearer, use esta versão do comando e substitua também o valor de `API_EXTERNA_TOKEN`:

```bash
API_EXTERNA_URL="https://sua-api.exemplo/v1" API_EXTERNA_TOKEN="token-da-api-externa" python main.py
```

Para testar outra URL, encerre o servidor com **Ctrl+C** e execute o comando novamente com o novo endereço. No Codespaces, a URL deve ser acessível a partir dele. Se o endereço for `localhost` no computador do professor, execute os dois servidores nesse mesmo computador ou use um endereço da API que seja acessível pelo Codespaces.

Deixe o servidor aberto. Em outro terminal, na mesma pasta, faça as duas consultas:

```bash
curl -i --cacert cert.pem -H 'Authorization: Bearer miguel-aula' https://localhost:5000/alunos/1
curl -i --cacert cert.pem -H 'Authorization: Bearer miguel-aula' https://localhost:5000/integracao
```

| Teste | Resultado esperado |
| --- | --- |
| `GET /alunos/1` | `200 OK` com o aluno Miguel, da turma ADS. O `curl` está consumindo a API do trabalho. |
| `GET /integracao` | `200 OK` com as listas `cursos` e `alunos` da API externa. A API do trabalho está fazendo as duas consultas. |

`miguel-aula` é o token de teste para chamar a API do trabalho. `API_EXTERNA_TOKEN` é o token que ela envia à outra API, quando necessário.

### Testar sem a URL da aula

Com o ambiente Python ativo, rode os comandos abaixo em um terminal na pasta do projeto. Se o servidor da porta 5000 já estiver aberto, pare-o com **Ctrl+C** antes de rodar este teste.

```bash
python -m flask --app main run --port 5001 &
API_EXTERNA_URL="http://127.0.0.1:5001" API_EXTERNA_TOKEN="miguel-aula" python main.py
```

Em outro terminal, repita o `curl` de `/integracao`. A instância de teste na porta 5001 usa os mesmos dados, então os nomes serão iguais. Os registros `GET /cursos` e `GET /alunos` na instância da porta 5001 confirmam as duas requisições.

## Rotas e respostas

| Rota GET | Resultado |
| --- | --- |
| `/` | Mensagem de que a API está rodando |
| `/cursos` | Lista de cursos |
| `/cursos/<id>` | Curso pelo ID |
| `/alunos` | Lista de alunos |
| `/alunos/<id>` | Aluno pelo ID |
| `/integracao` | Cursos e alunos obtidos da API externa |

| HTTP | Quando ocorre |
| --- | --- |
| `400` | O ID informado tem formato inválido. |
| `401` | O token da API do trabalho está ausente ou inválido. |
| `404` | O ID informado não foi encontrado. |
| `502` | A consulta à API externa falhou ou a resposta não era uma lista JSON. |
| `503` | A rota `/integracao` foi chamada sem `API_EXTERNA_URL` configurada. |

## Arquivos do projeto

- `main.py` contém a aplicação Flask.
- `requirements.txt` lista as dependências Python e `.python-version` indica a versão de referência.
- `cert.pem` e `key.pem` são o certificado e a chave de teste usados no HTTPS local da porta 5000. O argumento `--cacert cert.pem` permite que o `curl` verifique esse certificado.
