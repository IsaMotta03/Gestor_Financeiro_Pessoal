# Gestor Financeiro Pessoal

Aplicação web simples para controlar receitas e despesas pessoais.

- **Back-end:** Python puro (apenas biblioteca padrão: `http.server` + `sqlite3`). Os dados ficam em `financas.db`, criado automaticamente.
- **Front-end:** HTML, CSS e JavaScript puro.

## Funcionalidades

- Cadastrar receitas e despesas (descrição, valor, categoria e data)
- Listar e remover transações
- Filtrar por mês
- Resumo com total de receitas, despesas e saldo
- Despesas agrupadas por categoria

## Como executar

```bash
python3 app.py
```

Não há dependências para instalar (requer Python 3.9+).

Depois acesse <http://127.0.0.1:8000>.

## API

| Método | Rota                       | Descrição                               |
|--------|----------------------------|-----------------------------------------|
| GET    | `/api/transacoes?mes=AAAA-MM` | Lista transações (filtro opcional)   |
| POST   | `/api/transacoes`          | Cria transação (JSON)                   |
| DELETE | `/api/transacoes/<id>`     | Remove transação                        |
| GET    | `/api/resumo?mes=AAAA-MM`  | Totais e despesas por categoria         |
