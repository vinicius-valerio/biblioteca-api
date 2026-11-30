# API da Biblioteca

Projeto final da disciplina **Desenvolvimento Web 2** — uma API REST para gestão do
acervo e dos empréstimos de uma biblioteca, construída com Django REST Framework.

## 1. Domínio

A aplicação gerencia uma biblioteca: o cadastro do acervo (livros, seus autores e
categorias), o cadastro dos leitores e o ciclo de empréstimo e devolução.

O ponto central do domínio é o **controle de disponibilidade**: cada livro possui uma
quantidade de exemplares, e um empréstimo só pode ser registrado se ainda houver
exemplar livre. A disponibilidade não é um campo armazenado — ela é calculada a partir
dos empréstimos em aberto, de modo que nunca pode ficar dessincronizada do histórico.

## 2. Entidades

| Entidade | Descrição | Campos principais |
|---|---|---|
| `Autor` | Quem escreveu os livros | `nome`, `nacionalidade`, `data_nascimento` |
| `Categoria` | Classificação do acervo | `nome`, `descricao` |
| `Livro` | Obra do acervo | `titulo`, `isbn`, `ano_publicacao`, `editora`, `total_exemplares`, `autor`, `categoria` |
| `Leitor` | Quem pega livros emprestados | `nome`, `email`, `matricula`, `ativo` |
| `Emprestimo` | Saída e retorno de um exemplar | `livro`, `leitor`, `data_emprestimo`, `data_prevista_devolucao`, `data_devolucao` |

Relacionamentos:

- `Autor` 1 → N `Livro`
- `Categoria` 1 → N `Livro`
- `Livro` 1 → N `Emprestimo`
- `Leitor` 1 → N `Emprestimo`

Todas as chaves estrangeiras usam `on_delete=PROTECT`: não é possível excluir um autor
que possua livros, nem um livro que possua histórico de empréstimos. A tentativa
retorna erro em vez de apagar registros em cascata.

### Campos calculados

Não existem no banco; são derivados em tempo de leitura e expostos na API:

| Campo | Entidade | Como é obtido |
|---|---|---|
| `exemplares_disponiveis` | `Livro` | `total_exemplares` menos os empréstimos sem `data_devolucao` |
| `disponivel` | `Livro` | verdadeiro quando `exemplares_disponiveis` é maior que zero |
| `devolvido` | `Emprestimo` | verdadeiro quando `data_devolucao` está preenchida |
| `em_atraso` | `Emprestimo` | não devolvido e já passou de `data_prevista_devolucao` |

## 3. Regras de negócio

Implementadas no backend, em `biblioteca/serializers.py`, e verificáveis pela API.
Todas rodam antes de qualquer gravação e respondem `400` com a mensagem do campo.

**Na criação de um empréstimo** (`POST /api/emprestimos/`):

1. **Exemplar disponível** — um livro cujos exemplares estão todos emprestados não pode
   ser emprestado novamente.
2. **Leitor ativo** — leitor marcado como inativo não realiza empréstimos.
3. **Sem atraso pendente** — leitor com empréstimo vencido e não devolvido fica
   bloqueado para novos empréstimos.
4. **Limite por leitor** — no máximo 3 empréstimos ativos simultâneos.
5. **Sem duplicidade** — o mesmo leitor não pega dois exemplares do mesmo livro ao
   mesmo tempo.

**Na edição de um livro** (`PUT /api/livros/{id}/`):

6. **Total coerente** — `total_exemplares` não pode ser reduzido abaixo da quantidade
   de exemplares atualmente emprestados.

**Operação de domínio fora do CRUD** (`POST /api/emprestimos/{id}/devolver/`):

7. **Devolução** — grava a data de devolução e devolve o exemplar ao acervo. Um
   empréstimo já devolvido responde `400`.

### Prazo automático

A `data_prevista_devolucao` é calculada pelo model como 14 dias após a data do
empréstimo. O cliente não precisa informá-la.

## 4. Tecnologias

- Python 3.10+
- Django 5.2
- Django REST Framework
- django-filter (filtros)
- drf-spectacular (OpenAPI/Swagger)
- SQLite (banco de dados)
- uv (gerenciador de dependências)

## 5. Instalação e execução

### Pré-requisitos

- Python 3.10 ou superior
- [uv](https://docs.astral.sh/uv/) instalado:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Passos

```bash
git clone https://github.com/vinicius-valerio/biblioteca-api.git
cd biblioteca-api

uv sync                                   # instala as dependências
uv run python manage.py migrate           # cria o banco de dados
uv run python manage.py createsuperuser   # cria o usuário do admin
uv run python manage.py runserver         # sobe o servidor
```

A aplicação fica disponível em `http://127.0.0.1:8000/`.

O banco de dados **não** é versionado: ele é criado pelas migrations no passo
`migrate`. Por isso o projeto roda do zero após o clone.

### Dados de exemplo

Para popular o banco com um acervo de teste:

```bash
uv run python manage.py loaddata biblioteca/fixtures/exemplo.json
```

## 6. Documentação da API

Com o servidor no ar:

| Endereço | O que é |
|---|---|
| `/api/docs/` | Swagger UI — documentação interativa, permite disparar requisições |
| `/api/redoc/` | Redoc — mesma documentação em formato de leitura |
| `/api/schema/` | Documento OpenAPI 3 em YAML |
| `/api/` | Interface navegável do DRF |
| `/admin/` | Django Admin |

### Endpoints

Todos os recursos abaixo expõem o CRUD completo:

| Método | Rota | Ação | Sucesso |
|---|---|---|---|
| `GET` | `/api/{recurso}/` | Lista paginada | `200` |
| `GET` | `/api/{recurso}/{id}/` | Um registro | `200` |
| `POST` | `/api/{recurso}/` | Cria | `201` |
| `PUT` | `/api/{recurso}/{id}/` | Atualiza por completo | `200` |
| `PATCH` | `/api/{recurso}/{id}/` | Atualiza parcialmente | `200` |
| `DELETE` | `/api/{recurso}/{id}/` | Remove | `204` |

Onde `{recurso}` é um de: `autores`, `categorias`, `livros`, `leitores`, `emprestimos`.

Rota adicional, fora do CRUD:

| Método | Rota | Ação | Sucesso |
|---|---|---|---|
| `POST` | `/api/emprestimos/{id}/devolver/` | Registra a devolução | `200` |

### Códigos de status

| Código | Quando |
|---|---|
| `200 OK` | Leitura ou atualização bem-sucedida |
| `201 Created` | Registro criado |
| `204 No Content` | Registro excluído |
| `400 Bad Request` | Falha de validação ou regra de negócio violada |
| `404 Not Found` | Registro inexistente |

### Consultas

Disponíveis na listagem de qualquer recurso.

**Paginação** — toda listagem responde no formato:

```json
{
  "page": 1,
  "page_size": 10,
  "total_pages": 3,
  "results": []
}
```

| Parâmetro | Efeito |
|---|---|
| `page` | Página desejada. Página além da última devolve `200` com `results` vazio |
| `page_size` | Itens por página, até 100. Acima disso responde `400` |

**Busca textual** — `?search=termo`, parcial e sem diferenciar maiúsculas:

| Recurso | Campos pesquisados |
|---|---|
| `livros` | `titulo`, `isbn`, `editora`, nome do autor, nome da categoria |
| `autores` | `nome`, `nacionalidade` |
| `categorias` | `nome`, `descricao` |
| `leitores` | `nome`, `email`, `matricula` |
| `emprestimos` | título do livro, nome e matrícula do leitor |

**Ordenação** — `?ordering=campo` crescente, `?ordering=-campo` decrescente:

| Recurso | Campos aceitos |
|---|---|
| `livros` | `titulo`, `ano_publicacao`, `editora`, `autor__nome` |
| `autores` | `nome`, `data_nascimento` |
| `categorias` | `nome` |
| `leitores` | `nome`, `matricula` |
| `emprestimos` | `data_emprestimo`, `data_prevista_devolucao`, `data_devolucao` |

**Filtros**:

| Recurso | Parâmetro | Efeito |
|---|---|---|
| `livros` | `autor` | Id do autor |
| `livros` | `categoria` | Id da categoria |
| `livros` | `editora` | Trecho do nome da editora |
| `livros` | `ano_minimo`, `ano_maximo` | Faixa de ano de publicação |
| `livros` | `disponivel` | `true` ou `false`, conforme haja exemplar livre |
| `autores` | `nacionalidade` | Nacionalidade exata |
| `leitores` | `ativo` | `true` ou `false` |
| `emprestimos` | `livro`, `leitor` | Ids |
| `emprestimos` | `devolvido` | `true` ou `false` |
| `emprestimos` | `em_atraso` | `true` ou `false` |
| `emprestimos` | `data_inicio`, `data_fim` | Faixa da data de empréstimo |

Os quatro mecanismos se combinam na mesma requisição:

```text
GET /api/livros/?search=machado&ano_minimo=1850&ordering=-ano_publicacao&page=1&page_size=5
```

### Exemplo de corpo

`POST /api/livros/`

```json
{
  "titulo": "Dom Casmurro",
  "isbn": "7654834567123",
  "ano_publicacao": 1899,
  "editora": "Companhia das Letras",
  "total_exemplares": 3,
  "autor": 1,
  "categoria": 1
}
```

Resposta `201`, acrescentando os campos derivados:

```json
{
  "id": 5,
  "titulo": "Dom Casmurro",
  "isbn": "7654834567123",
  "ano_publicacao": 1899,
  "editora": "Companhia das Letras",
  "total_exemplares": 3,
  "autor": 1,
  "autor_nome": "Machado de Assis",
  "categoria": 1,
  "categoria_nome": "Romance",
  "exemplares_disponiveis": 3,
  "disponivel": true
}
```

`POST /api/emprestimos/`

```json
{
  "livro": 5,
  "leitor": 1
}
```

Resposta `400` quando a regra de negócio barra a operação:

```json
{
  "livro": ["Não há exemplares disponíveis de 'Dom Casmurro'."]
}
```

## 7. Como testar

O arquivo [`testar_api.sh`](testar_api.sh) executa um roteiro que demonstra o CRUD, as
validações e a regra de negócio de ponta a ponta. Com o servidor rodando:

```bash
./testar_api.sh
```

O ciclo mais importante é este: um livro com um único exemplar é emprestado (`201`),
um segundo pedido para o mesmo livro é recusado (`400`), a devolução é registrada
(`200`) e o mesmo pedido que falhou agora é aceito (`201`).

## 8. URLs da aplicação publicada

A aplicação está publicada no PythonAnywhere e disponível para acesso externo:

| Recurso | URL |
|---|---|
| API | https://viniciusvalerio.pythonanywhere.com/api/ |
| Documentação (Swagger) | https://viniciusvalerio.pythonanywhere.com/api/docs/ |
| Documentação (Redoc) | https://viniciusvalerio.pythonanywhere.com/api/redoc/ |
| Esquema OpenAPI | https://viniciusvalerio.pythonanywhere.com/api/schema/ |
| Django Admin | https://viniciusvalerio.pythonanywhere.com/admin/ |

As credenciais de acesso ao Admin foram informadas na entrega pelo SIGAA e não
constam neste repositório.

O roteiro de testes também roda contra a aplicação publicada:

```bash
API=https://viniciusvalerio.pythonanywhere.com/api ./testar_api.sh
```

O ambiente publicado tem seu próprio banco de dados, criado pelas mesmas migrations
e populado com a mesma fixture de exemplo descrita na seção 5.

## 9. Autor

Vinícius Teixeira Valério — Desenvolvimento Web 2, 2026.
