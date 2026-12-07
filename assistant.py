"""Lógica determinística do LogiAssist AI: respostas limitadas à base local."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


def normalize(text: str) -> str:
    """Remove acentos e padroniza texto para busca simples."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", text.lower()).strip()


def load_knowledge(data_dir: Path = DATA_DIR) -> dict[str, Any]:
    """Carrega e valida os arquivos locais de conhecimento."""
    stock_path = data_dir / "estoque.csv"
    inventory_path = data_dir / "inventario.csv"
    procedures_path = data_dir / "procedimentos.json"
    indicators_path = data_dir / "indicadores.json"

    required = [stock_path, inventory_path, procedures_path, indicators_path]
    missing = [str(path.name) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Arquivos ausentes na base de conhecimento: {', '.join(missing)}")

    stock = pd.read_csv(stock_path).fillna("")
    inventory = pd.read_csv(inventory_path).fillna("")
    procedures = json.loads(procedures_path.read_text(encoding="utf-8"))
    indicators = json.loads(indicators_path.read_text(encoding="utf-8"))

    required_stock_cols = {"sku", "produto", "quantidade_sistema", "endereco", "estoque_minimo"}
    if not required_stock_cols.issubset(stock.columns):
        raise ValueError("O arquivo estoque.csv não contém todas as colunas obrigatórias.")

    return {
        "stock": stock,
        "inventory": inventory,
        "procedures": procedures,
        "indicators": indicators,
    }


def _contains_any(text: str, terms: list[str]) -> bool:
    normalized = normalize(text)
    return any(normalize(term) in normalized for term in terms)


def _find_product(question: str, stock: pd.DataFrame):
    q = normalize(question)
    # SKU exato tem prioridade.
    for _, row in stock.iterrows():
        sku = normalize(row["sku"])
        if sku and sku in q:
            return row
    # Correspondência pelo nome completo ou por tokens significativos.
    candidates = []
    for _, row in stock.iterrows():
        name = normalize(row["produto"])
        if name and name in q:
            return row
        tokens = [t for t in name.split() if len(t) >= 4]
        score = sum(1 for token in tokens if token in q)
        if score:
            candidates.append((score, row))
    if candidates:
        candidates.sort(key=lambda item: item[0], reverse=True)
        if len(candidates) == 1 or candidates[0][0] > candidates[1][0]:
            return candidates[0][1]
    return None


def _format_qty(value: Any) -> str:
    try:
        return str(int(float(value)))
    except (TypeError, ValueError):
        return str(value)


def answer_question(question: str, knowledge: dict[str, Any] | None = None) -> dict[str, Any]:
    """Responde com base nos dados disponíveis. Não realiza alterações operacionais."""
    question = str(question).strip()
    if not question:
        return {
            "status": "insufficient",
            "answer": "Digite uma pergunta para começar.",
            "sources": [],
            "next_action": "Informe um produto, SKU ou processo que deseja consultar."
        }

    kb = knowledge or load_knowledge()
    q = normalize(question)
    stock = kb["stock"]
    inventory = kb["inventory"]

    # Se a pergunta contém um SKU explícito que não existe, não desviar para outro assunto.
    sku_match = re.search(r"\b[A-Z]{2,5}-\d{3,}\b", question.upper())
    if sku_match and stock["sku"].astype(str).str.upper().eq(sku_match.group(0)).sum() == 0:
        return {
            "status": "insufficient",
            "answer": f"O SKU **{sku_match.group(0)}** não foi encontrado na base de conhecimento. Não há dados suficientes para informar saldo ou endereço.",
            "sources": [],
            "next_action": "Confirme o código do produto ou inclua o cadastro em uma fonte autorizada."
        }

    # Indicadores: consulta pelo nome ou por termos associados.
    indicator_terms = ["indicador", "kpi", "acuracidade", "giro", "cobertura"]
    if _contains_any(q, indicator_terms):
        matches = [
            item for item in kb["indicators"]
            if normalize(item["nome"]) in q
            or any(term in q for term in normalize(item["nome"]).split() if len(term) > 3)
        ]
        if not matches and "indicador" in q or ("kpi" in q and not matches):
            matches = kb["indicators"]
        if matches:
            item = matches[0]
            return {
                "status": "answered",
                "answer": (
                    f"**{item['nome']}**\n\n{item['descricao']}\n\n"
                    f"**Fórmula:** {item['formula']}\n\n"
                    f"**Observação:** {item['observacao']}"
                ),
                "sources": ["data/indicadores.json"],
                "next_action": "Defina o período e a granularidade da medição antes de calcular o indicador."
            }

    # Divergências gerais.
    asks_discrepancy = (
        _contains_any(q, ["divergencia", "divergências", "diferenca", "diferença"])
        and _contains_any(q, ["existem", "listar", "liste", "quais", "mostre", "estoque", "geral"])
        and not _contains_any(q, ["como tratar", "como proceder", "procedimento", "o que fazer"])
    )
    product = _find_product(question, stock)

    if asks_discrepancy and product is None:
        merged = inventory.copy()
        merged["diferenca"] = (
            pd.to_numeric(merged["quantidade_fisica"], errors="coerce").fillna(0)
            - pd.to_numeric(merged["quantidade_sistema"], errors="coerce").fillna(0)
        )
        discrepancies = merged[merged["diferenca"] != 0]
        if discrepancies.empty:
            detail = "A base não apresenta divergências nas contagens registradas."
        else:
            lines = []
            for _, row in discrepancies.iterrows():
                diff = int(row["diferenca"])
                label = "falta física" if diff < 0 else "sobra física"
                lines.append(
                    f"- **{row['produto']} ({row['sku']}):** sistema {_format_qty(row['quantidade_sistema'])}, "
                    f"físico {_format_qty(row['quantidade_fisica'])}, diferença {diff:+d} ({label})."
                )
            detail = "\n".join(lines)
        return {
            "status": "answered",
            "answer": f"**Resultado das contagens disponíveis**\n\n{detail}",
            "sources": ["data/inventario.csv"],
            "next_action": "Priorize a recontagem dos itens divergentes e investigue movimentações pendentes. Não ajuste o sistema sem aprovação."
        }


    # Procedimentos operacionais.
    procedure_matches = [
        item for item in kb["procedures"]
        if _contains_any(q, item.get("termos", []))
        or normalize(item["titulo"]) in q
    ]
    if procedure_matches:
        item = procedure_matches[0]
        steps = "\n".join(f"{i}. {step}" for i, step in enumerate(item["etapas"], start=1))
        return {
            "status": "answered",
            "answer": f"**{item['titulo']}**\n\n{steps}",
            "sources": [f"data/procedimentos.json — {item['id']}"],
            "next_action": "Siga o procedimento interno aprovado pela sua empresa e valide as etapas com o responsável."
        }

    if product is not None:
        sku = str(product["sku"])
        inv_rows = inventory[inventory["sku"].astype(str).str.upper() == sku.upper()]
        qty_system = _format_qty(product["quantidade_sistema"])
        qty_min = _format_qty(product["estoque_minimo"])
        answer = (
            f"**{product['produto']} ({sku})**\n\n"
            f"- Quantidade no sistema: **{qty_system} {product['unidade'] if 'unidade' in product else 'un.'}**\n"
            f"- Endereço cadastrado: **{product['endereco']}**\n"
            f"- Estoque mínimo: **{qty_min}**"
        )
        sources = ["data/estoque.csv"]
        next_action = "Confira a posição física e as movimentações recentes antes de tomar uma decisão."
        if not inv_rows.empty:
            inv = inv_rows.iloc[0]
            physical = _format_qty(inv["quantidade_fisica"])
            system = _format_qty(inv["quantidade_sistema"])
            diff = int(float(inv["quantidade_fisica"]) - float(inv["quantidade_sistema"]))
            answer += (
                f"\n- Última contagem física registrada: **{physical}**\n"
                f"- Diferença físico − sistema: **{diff:+d}**"
            )
            sources.append("data/inventario.csv")
            if diff != 0:
                next_action = "A contagem apresenta divergência. Faça uma recontagem e investigue movimentações antes de solicitar qualquer ajuste."
            else:
                next_action = "A última contagem registrada coincide com o saldo sistêmico. Mantenha a rotina de inventário."
        return {
            "status": "answered",
            "answer": answer,
            "sources": sources,
            "next_action": next_action
        }

    # Não inferir dados ausentes.
    return {
        "status": "insufficient",
        "answer": (
            "Não encontrei informação suficiente na base de conhecimento para responder com segurança. "
            "Não vou presumir quantidade, endereço ou procedimento."
        ),
        "sources": [],
        "next_action": "Confira o nome ou SKU e, se necessário, atualize a base com uma fonte autorizada."
    }
