"""Testes offline do validador de workflow n8n."""

from __future__ import annotations

from pathlib import Path

import pytest

from validador import carregar_workflow, resumo, validar

WORKFLOW_OK = {
    "name": "demo",
    "nodes": [
        {"name": "Webhook", "type": "n8n-nodes-base.webhook"},
        {"name": "Responder", "type": "n8n-nodes-base.respondToWebhook"},
    ],
    "connections": {"Webhook": {"main": [[{"node": "Responder", "type": "main", "index": 0}]]}},
}


def test_workflow_valido() -> None:
    """Workflow mínimo com trigger webhook é válido."""
    assert validar(WORKFLOW_OK) == []


def test_sem_nodes() -> None:
    """Workflow vazio é inválido."""
    assert validar({"nodes": []}) == ["workflow sem nodes"]


def test_node_duplicado() -> None:
    """Nomes de nodes não podem repetir."""
    wf = {
        **WORKFLOW_OK,
        "nodes": [
            {"name": "Webhook", "type": "n8n-nodes-base.webhook"},
            {"name": "Webhook", "type": "n8n-nodes-base.set"},
        ],
    }
    assert any("duplicado" in e for e in validar(wf))


def test_conexao_para_node_inexistente() -> None:
    """Conexão apontando para node ausente é erro."""
    wf = {**WORKFLOW_OK, "connections": {"Webhook": {"main": [[{"node": "Sumiu"}]]}}}
    assert any("inexistente" in e for e in validar(wf))


def test_conexao_de_node_inexistente() -> None:
    """Conexão partindo de node ausente é erro."""
    wf = {**WORKFLOW_OK, "connections": {"Fantasma": {"main": [[]]}}}
    assert any("Fantasma" in e for e in validar(wf))


def test_sem_trigger() -> None:
    """Workflow sem nó de trigger é inválido."""
    wf = {"nodes": [{"name": "Set", "type": "n8n-nodes-base.set"}], "connections": {}}
    assert any("trigger" in e for e in validar(wf))


def test_node_sem_type() -> None:
    """Node sem type é apontado."""
    wf = {"nodes": [{"name": "Webhook"}], "connections": {}}
    assert any("sem type" in e for e in validar(wf))


def test_resumo() -> None:
    """Resumo informa nome, total e nomes."""
    r = resumo(WORKFLOW_OK)
    assert r["nome"] == "demo"
    assert r["total_nodes"] == 2
    assert r["nodes"] == ["Webhook", "Responder"]


def test_carregar_workflow_do_repo() -> None:
    """O workflow.json do repositório é válido."""
    caminho = Path(__file__).resolve().parent / "workflow.json"
    wf = carregar_workflow(caminho)
    assert validar(wf) == []


def test_carregar_json_invalido(tmp_path) -> None:
    """Arquivo que não é objeto JSON levanta ValueError."""
    arquivo = tmp_path / "wf.json"
    arquivo.write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ValueError, match="objeto"):
        carregar_workflow(arquivo)


def test_node_nao_objeto() -> None:
    """Node que não é dicionário é apontado sem quebrar."""
    wf = {"nodes": ["x", {"name": "Webhook", "type": "n8n-nodes-base.webhook"}], "connections": {}}
    assert "node 0 não é objeto" in validar(wf)


def test_node_sem_name() -> None:
    """Node sem nome é apontado."""
    wf = {"nodes": [{"type": "n8n-nodes-base.webhook"}], "connections": {}}
    assert "node 0 sem name" in validar(wf)


def test_connections_nao_objeto() -> None:
    """connections fora do formato levanta erro."""
    wf = {**WORKFLOW_OK, "connections": []}
    assert "connections deve ser um objeto" in validar(wf)


def test_connection_malformada_ignorada() -> None:
    """Grupo/ligação malformados são ignorados sem exceção."""
    wf = {
        **WORKFLOW_OK,
        "connections": {
            "Webhook": {"main": [[{"node": "Responder"}]]},
            "Responder": "nao-e-dict",
        },
    }
    assert validar(wf) == []
    wf2 = {**WORKFLOW_OK, "connections": {"Webhook": {"main": ["x"]}}}
    assert validar(wf2) == []


def test_main_valida_workflow_do_repo() -> None:
    """main() roda sobre workflow.json e retorna 0."""
    from validador import main

    assert main() == 0
