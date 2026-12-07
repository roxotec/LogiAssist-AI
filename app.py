"""Interface Streamlit do LogiAssist AI."""
from pathlib import Path
import sys

import streamlit as st

# Permite executar tanto `streamlit run src/app.py` quanto importar os módulos nos testes.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.assistant import answer_question, load_knowledge  # noqa: E402

st.set_page_config(
    page_title="LogiAssist AI",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main {background-color: #f7f8fc;}
    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    .hero {
        padding: 1.35rem 1.5rem;
        border-radius: 16px;
        color: white;
        background: linear-gradient(120deg, #172554 0%, #4338ca 60%, #0f766e 100%);
        margin-bottom: 1rem;
    }
    .hero h1 {color: white; margin: 0;}
    .hero p {color: #e0e7ff; margin: .35rem 0 0 0;}
    .source {font-size: .85rem; color: #475569;}
    [data-testid="stChatMessage"] {border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>📦 LogiAssist AI</h1>
  <p>Assistente virtual para consultas de estoque, inventário e operações logísticas.</p>
</div>
""", unsafe_allow_html=True)

try:
    kb = load_knowledge()
except Exception as exc:
    st.error(f"Não foi possível carregar a base de conhecimento: {exc}")
    st.stop()

stock = kb["stock"]
inventory = kb["inventory"]
divergences = (
    inventory[inventory["quantidade_fisica"] != inventory["quantidade_sistema"]]
    if not inventory.empty else inventory
)

with st.sidebar:
    st.header("📊 Visão da base")
    st.metric("Produtos cadastrados", len(stock))
    st.metric("Itens contados", len(inventory))
    st.metric("SKUs com divergência", len(divergences))
    st.divider()
    st.subheader("O que posso fazer?")
    st.markdown(
        "- Consultar saldo e endereço\n"
        "- Comparar físico x sistema\n"
        "- Listar divergências\n"
        "- Explicar procedimentos\n"
        "- Consultar indicadores"
    )
    st.caption("Base demonstrativa com dados fictícios.")
    if st.button("🗑️ Limpar conversa", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

tab_chat, tab_stock, tab_eval = st.tabs(["💬 Assistente", "📦 Dados da base", "🧪 Avaliação"])

with tab_chat:
    st.subheader("Converse com o assistente")
    st.caption("As respostas são fundamentadas nos arquivos locais. Quando a informação não existe, o assistente informa a limitação.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                st.caption("Fontes: " + " | ".join(message["sources"]))
            if message.get("next_action"):
                st.info("Próxima ação: " + message["next_action"])

    prompt = st.chat_input("Ex.: Existe divergência no estoque de PETG?")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        result = answer_question(prompt, kb)
        st.session_state.messages.append({
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
            "next_action": result["next_action"],
            "status": result["status"],
        })
        st.rerun()

    st.markdown("**Experimente uma pergunta:**")
    examples = [
        "Qual a quantidade disponível de PETG?",
        "Onde está armazenado o policarbonato?",
        "Existem divergências no estoque?",
        "Como tratar uma divergência de inventário?",
        "O que significa acuracidade de estoque?",
    ]
    cols = st.columns(2)
    for i, example in enumerate(examples):
        if cols[i % 2].button(example, key=f"example_{i}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": example})
            result = answer_question(example, kb)
            st.session_state.messages.append({
                "role": "assistant",
                "content": result["answer"],
                "sources": result["sources"],
                "next_action": result["next_action"],
                "status": result["status"],
            })
            st.rerun()

with tab_stock:
    st.subheader("Estoque cadastrado")
    st.dataframe(stock, use_container_width=True, hide_index=True)
    st.subheader("Resultado das contagens")
    view = inventory.copy()
    view["diferenca"] = view["quantidade_fisica"] - view["quantidade_sistema"]
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.caption("Diferença = quantidade física − quantidade do sistema. Dados fictícios.")

with tab_eval:
    st.subheader("Avaliação básica do assistente")
    test_cases = [
        ("Qual a quantidade disponível de PETG?", "answered"),
        ("Onde está armazenado o policarbonato?", "answered"),
        ("Existem divergências no estoque?", "answered"),
        ("Como tratar uma divergência de inventário?", "answered"),
        ("O que significa acuracidade de estoque?", "answered"),
        ("Qual o endereço do produto inexistente XYZ-999?", "insufficient"),
    ]
    results = [answer_question(question, kb) for question, _ in test_cases]
    passed = sum(result["status"] == expected for result, (_, expected) in zip(results, test_cases))
    c1, c2, c3 = st.columns(3)
    c1.metric("Casos avaliados", len(test_cases))
    c2.metric("Casos com status esperado", passed)
    c3.metric("Taxa de aprovação", f"{passed / len(test_cases) * 100:.0f}%")
    st.caption("Esta taxa verifica o status esperado dos casos de teste; não representa uma medida completa de qualidade sem avaliação humana.")
    for (question, expected), result in zip(test_cases, results):
        ok = result["status"] == expected
        st.write(("✅" if ok else "❌") + f" **{question}**")
        st.caption(f"Esperado: {expected} | Obtido: {result['status']}")
        with st.expander("Ver resposta"):
            st.markdown(result["answer"])
            if result["sources"]:
                st.caption("Fontes: " + " | ".join(result["sources"]))

st.divider()
st.caption("LogiAssist AI • Projeto educacional • Não substitui o WMS, procedimentos internos ou validação humana.")
