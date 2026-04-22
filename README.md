# Agente GenAI para Análise de E-Commerce

Projeto em Python para consultas e análises em linguagem natural sobre um banco SQLite de e-commerce. A aplicação converte perguntas em SQL com Gemini 2.5 Flash, aplica guardrails para permitir apenas leitura e devolve uma resposta analítica em português.

## O que o projeto faz

- Recebe uma pergunta em linguagem natural.
- Inspeciona automaticamente o schema do `banco.db`.
- Gera uma consulta SQL com Gemini 2.5 Flash.
- Valida a query para aceitar apenas comandos de leitura.
- Executa a consulta no SQLite.
- Resume o resultado em português com foco analítico.
- Pode ser usado via terminal ou via FastAPI.

## Stack

- Python 3.11+
- Gemini 2.5 Flash
- SQLite3
- FastAPI

## Estrutura

```text
.
|-- app.py
|-- requirements.txt
|-- .env.example
|-- README.md
|-- src/
|   `-- ecommerce_agent/
|       |-- __init__.py
|       |-- api.py
|       |-- config.py
|       |-- db.py
|       |-- guardrails.py
|       |-- llm.py
|       |-- prompts.py
|       `-- service.py
`-- tests/
    `-- test_guardrails.py
```

## Pré-requisitos

1. Ter Python 3.11 ou superior instalado.
2. Ter uma chave da Gemini API.
3. Baixar o arquivo `banco.db` da atividade e colocá-lo na raiz do projeto.

## Como executar

1. Clone o repositório:

```bash
git clone <url-do-seu-repo>
cd <nome-do-repo>
```

2. Crie e ative um ambiente virtual:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Crie o arquivo `.env` com base no exemplo:

```bash
copy .env.example .env
```

Preencha:

- `GEMINI_API_KEY`
- `GEMINI_MODEL` se quiser trocar para `gemini-2.5-flash-lite`
- `SQLITE_DB_PATH`, se o banco não estiver na raiz

5. Coloque o arquivo `banco.db` na raiz do projeto.

## Executando via terminal

```bash
python app.py --question "Top 10 produtos mais vendidos"
```

Modo interativo:

```bash
python app.py
```

## Executando via API

```bash
uvicorn src.ecommerce_agent.api:app --reload
```

Acesse:

- `GET /health`
- `POST /ask`

Exemplo de body:

```json
{
  "question": "Qual a receita total por categoria de produto?"
}
```

## Exemplos de perguntas

- Quais são os 10 produtos mais vendidos?
- Qual a receita total por categoria de produto?
- Qual a quantidade de pedidos por status?
- Qual o percentual de pedidos entregues no prazo por estado do consumidor?
- Qual a média de avaliação geral dos pedidos?
- Quais vendedores possuem a melhor média de avaliação?
- Quais estados têm maior volume de pedidos e maior ticket médio?
- Quais estados apresentam maior atraso?

## Guardrails implementados

- Apenas queries `SELECT` ou `WITH`.
- Bloqueio de múltiplas instruções na mesma execução.
- Bloqueio de comandos DDL e DML como `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER` e similares.
- Limite automático de linhas para evitar respostas exageradas.
- Execução somente em SQLite local.

## Possíveis melhorias

- Histórico de perguntas.
- Dashboard com gráficos.
- Cache de schema.
- Avaliação automática de perguntas e respostas.
- Few-shots com exemplos mais aderentes ao banco real.
- Anonimização de colunas sensíveis.

## Testes

```bash
python -m unittest discover -s tests
```

## Observações para a entrega

- O projeto atende ao requisito de uso de Python e Gemini 2.5 Flash.
- Não depende de interface visual para funcionar.
- O schema é descoberto automaticamente a partir do `banco.db`.
- O README já descreve o passo a passo necessário para execução.

## Fontes usadas para a integração com Gemini

- [Google AI for Developers - Text generation](https://ai.google.dev/gemini-api/docs/text-generation)
- [Google AI for Developers - Gemini API libraries](https://ai.google.dev/gemini-api/docs/downloads)
