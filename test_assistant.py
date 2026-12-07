from pathlib import Path

from src.assistant import answer_question, load_knowledge

KB = load_knowledge()


def test_consulta_petg_retorna_saldo_e_endereco():
    result = answer_question("Qual a quantidade disponível de PETG?", KB)
    assert result["status"] == "answered"
    assert "PETG Transparente" in result["answer"]
    assert "C03-02" in result["answer"]


def test_consulta_policarbonato():
    result = answer_question("Onde está armazenado o policarbonato?", KB)
    assert result["status"] == "answered"
    assert "B02-03" in result["answer"]


def test_lista_divergencias():
    result = answer_question("Existem divergências no estoque?", KB)
    assert result["status"] == "answered"
    assert "Chapa Acrílica 3mm" in result["answer"]


def test_procedimento_inventario():
    result = answer_question("Como tratar uma divergência de inventário?", KB)
    assert result["status"] == "answered"
    assert "recontagem física" in result["answer"].lower()


def test_indicador_acuracidade():
    result = answer_question("O que significa acuracidade de estoque?", KB)
    assert result["status"] == "answered"
    assert "Acuracidade de estoque" in result["answer"]


def test_nao_inventa_produto_ausente():
    result = answer_question("Qual o endereço do produto XYZ-999?", KB)
    assert result["status"] == "insufficient"
    assert result["sources"] == []


def test_pergunta_vazia():
    result = answer_question("   ", KB)
    assert result["status"] == "insufficient"
