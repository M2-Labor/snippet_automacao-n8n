# automacao-n8n

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_automacao-n8n/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_automacao-n8n/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-15%20passed-brightgreen)

Automação low-code com **n8n**: workflow de triagem por IA (Webhook →
HTTP/LLM → IF urgente → resposta) exportado em JSON, mais um validador
estrutural em Python para versionar e conferir o fluxo antes de importar.
Stdlib only.

## Em 30 segundos

- **Problema:** fluxo low-code sem versionamento e sem validação quebra na importação.
- **Decisão:** versionar o workflow n8n em JSON e validar nodes, conexões e trigger antes de importar.
- **Prova:** valida o workflow de triagem (4 nodes) e 10 testes offline.
- **Limitação:** não executa o workflow (requer instância n8n); nó HTTP aponta para URL de exemplo.

## Como rodar

```bash
python run.py
```

Importar no n8n: **Workflows → Import from File** → `workflow.json`.

Testes:

```bash
python -m pytest -q --cov=validador --cov-report=term
```

## O que prova

- Fluxo n8n versionado em JSON (nodes, conexões, settings) — **low-code comversionamento**
- Validador confere: nodes presentes, nomes únicos, trigger obrigatório, conexões apontando para nodes existentes
- Detecta erros comuns de importação (node duplicado, conexão órfã, sem trigger)
- 10 testes offline (sem instância n8n)

## Output real

```text
$ python run.py
resumo: {'nome': 'Triagem IA de chamados', 'total_nodes': 4, 'nodes': ['Webhook', 'Classificar com IA', 'Se urgente', 'Responder']}
workflow valido: 0 erros
```

## Limitação

Validação estrutural, não executa o workflow (requer instância n8n). O nó HTTP
aponta para uma URL de exemplo. Próximo passo: subir n8n em Docker e testar
o webhook ponta a ponta.

## Estrutura

```text
workflow.json     # export n8n versionado
validador.py      # valida nodes/conexões/trigger
run.py            # roda o validador
test_validador.py
```
