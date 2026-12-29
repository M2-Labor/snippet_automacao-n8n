"""Validador de workflow n8n exportado em JSON.

Automação low-code: o workflow ``workflow.json`` (Webhook → IA → resposta)
é validado estruturalmente (nós, conexões e trigger) antes de importar no n8n.
Stdlib only — sem chamada à API.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

TIPOS_TRIGGER = (".webhook", ".scheduleTrigger", ".cron", ".manualTrigger", ".start")


def carregar_workflow(caminho: str | Path) -> dict[str, Any]:
    """Carrega o workflow JSON.

    Args:
        caminho: Caminho do arquivo JSON.

    Returns:
        Dicionário do workflow.

    Raises:
        ValueError: Se o arquivo não contiver um objeto JSON válido.
    """
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if not isinstance(dados, dict):
        raise ValueError("workflow deve ser um objeto JSON")
    return dados


def validar(workflow: dict[str, Any]) -> list[str]:
    """Valida estrutura mínima de um workflow n8n.

    Args:
        workflow: JSON do workflow.

    Returns:
        Lista de erros (vazia = válido).
    """
    erros: list[str] = []
    nos = workflow.get("nodes")
    if not isinstance(nos, list) or not nos:
        return ["workflow sem nodes"]

    nomes: list[str] = []
    for i, no in enumerate(nos):
        if not isinstance(no, dict):
            erros.append(f"node {i} não é objeto")
            continue
        nome = no.get("name")
        tipo = no.get("type")
        if not nome:
            erros.append(f"node {i} sem name")
        else:
            nomes.append(str(nome))
        if not tipo:
            erros.append(f"node {i} sem type")

    duplicados = {n for n in nomes if nomes.count(n) > 1}
    for nome in sorted(duplicados):
        erros.append(f"node duplicado: {nome}")

    if not any(str(no.get("type", "")).endswith(TIPOS_TRIGGER) for no in nos if isinstance(no, dict)):
        erros.append("workflow sem trigger (webhook/schedule/manual)")

    conexoes = workflow.get("connections", {})
    if not isinstance(conexoes, dict):
        erros.append("connections deve ser um objeto")
        return erros

    for origem, grupos in conexoes.items():
        if origem not in nomes:
            erros.append(f"conexão parte de node inexistente: {origem}")
        if not isinstance(grupos, dict):
            continue
        for destinos in grupos.get("main", []):
            for ligacao in destinos if isinstance(destinos, list) else []:
                if not isinstance(ligacao, dict):
                    continue
                alvo = ligacao.get("node")
                if alvo not in nomes:
                    erros.append(f"conexão aponta para node inexistente: {alvo}")

    return erros


def resumo(workflow: dict[str, Any]) -> dict[str, Any]:
    """Resume o workflow (nome, quantidade e tipos de nodes).

    Args:
        workflow: JSON do workflow.

    Returns:
        Dicionário com nome, total e nomes dos nodes.
    """
    nos = workflow.get("nodes", [])
    lista = [no for no in nos if isinstance(no, dict)]
    return {
        "nome": str(workflow.get("name", "")),
        "total_nodes": len(lista),
        "nodes": [str(no.get("name", "")) for no in lista],
    }


def main() -> int:
    """Valida o ``workflow.json`` do repositório e imprime o resultado.

    Returns:
        ``0`` se válido; ``1`` caso contrário.
    """
    caminho = Path(__file__).resolve().parent / "workflow.json"
    workflow = carregar_workflow(caminho)
    erros = validar(workflow)
    print("resumo:", resumo(workflow))
    if erros:
        print("erros:", erros)
        return 1
    print("workflow valido: 0 erros")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
