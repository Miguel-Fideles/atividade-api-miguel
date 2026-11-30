# Atividade prática de API com Python e Flask

Miguel Fideles Lopes Oliveira · 4º ADS

A atividade original expõe cursos e alunos em JSON. A continuação demonstra uma API consumindo a outra por HTTP, com autenticação Bearer e HTTPS na API principal.

## Executar a demonstração

Com Python 3.10 ou mais recente, abra a pasta deste repositório em um terminal e instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Em três terminais, na mesma pasta, execute um comando por terminal e mantenha os três abertos:

| Terminal | Comando | Serviço |
| --- | --- | --- |
| 1 | `python app.py` | API principal em `https://localhost:5000` |
| 2 | `python api_demonstracao.py` | Segunda API em `http://127.0.0.1:5001` |
| 3 | `python painel_api.py` | Painel em `http://localhost:8080` |

No Windows, use `py` se `python` estiver indisponível. No Linux, use `python3` se necessário. No primeiro arranque, `app.py` gera automaticamente um certificado TLS local e a chave correspondente.

Abra [http://localhost:8080](http://localhost:8080). Se estiver no Google Cloud Shell, use a opção **Visualização da Web → Visualizar na porta 8080**.

| Botão | Requisições feitas | Resultado esperado |
| --- | --- | --- |
| **Consultar outra API** | A API do Miguel recebe `GET /externo` e consulta `/cursos` e `/alunos` na segunda API. | `HTTP 200` e **Aluno da API de demonstração**. |
| **Consultar minha API pela outra** | A segunda API recebe `GET /miguel` e consulta `/cursos` e `/alunos` na API do Miguel, enviando o token. | `HTTP 200` e **Miguel**. |

## Rotas da API principal

| Método e rota | Retorno |
| --- | --- |
| `GET /` | Mensagem de funcionamento |
| `GET /cursos` | Lista de cursos |
| `GET /cursos/<id>` | Curso por ID, ou `404` se o ID não existir |
| `GET /alunos` | Lista de alunos |
| `GET /alunos/<id>` | Aluno por ID, ou `404` se o ID não existir |
| `GET /externo` | Cursos e alunos da API externa, ou `502` se a consulta falhar |

As rotas da API principal usam `Authorization: Bearer miguel-aula` na demonstração. Sem token válido, a API retorna `401`. O painel envia o token automaticamente.

## Conectar à API da aula

A versão de demonstração já vem com uma segunda API em Python para reproduzir os dois sentidos da integração. Com a URL ativa da API da aula, defina a variável de ambiente `API_EXTERNA_URL` com a URL base antes de iniciar `app.py`. Se a API da aula exigir autenticação, defina também `API_EXTERNA_TOKEN` com o token fornecido. A API externa deve servir `GET /cursos` e `GET /alunos` como listas JSON.
