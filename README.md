# LogiAssist AI
### Assistente Virtual Inteligente para Gestão de Estoque e Operações Logísticas

O **LogiAssist AI** é um assistente demonstrativo desenvolvido em Python e Streamlit para apoiar profissionais de logística na consulta de estoque, identificação de divergências, localização de produtos e consulta a procedimentos operacionais.

> **Aviso:** os dados incluídos neste repositório são fictícios e servem exclusivamente para demonstração. O projeto não se conecta a um WMS/ERP e não altera estoques.

## Problema
Em operações logísticas, informações de estoque, endereçamento e procedimentos podem estar distribuídas em diferentes arquivos. Isso dificulta consultas rápidas e a identificação de divergências.

## Solução
Uma interface conversacional que consulta uma base local CSV/JSON, responde com informações rastreáveis e informa quando não encontra evidências suficientes.

## Funcionalidades
- Consulta de produtos, quantidades e endereços.
- Comparação entre estoque físico e sistêmico.
- Identificação de divergências.
- Consulta de procedimentos logísticos.
- Consulta ao glossário de indicadores.
- Respostas com fontes e recomendação de próxima ação.
- Registro de conversas na sessão.
- Painel simples de avaliação e testes automatizados.

## Os seis passos do desafio DIO

1. **Documentação:** `docs/01-documentacao-agente.md`
2. **Base de conhecimento:** `data/` e `docs/02-base-conhecimento.md`
3. **Prompts:** `docs/03-prompts.md`
4. **Aplicação funcional:** `src/` e `docs/04-aplicacao.md`
5. **Avaliação e métricas:** `docs/05-avaliacao-metricas.md` e `tests/`
6. **Pitch:** `docs/06-pitch.md`

## Tecnologias
- Python 3.10+
- Streamlit
- Pandas
- JSON e CSV
- Pytest

## Como executar no Windows (PowerShell)

```powershell
# 1. Entre na pasta do projeto
cd LogiAssist-AI

# 2. Crie um ambiente virtual
py -m venv .venv

# 3. Ative o ambiente virtual
.\.venv\Scripts\Activate.ps1

# 4. Instale as dependências
python -m pip install -r requirements.txt

# 5. Execute a aplicação
python -m streamlit run src/app.py
```

Se o PowerShell bloquear a ativação do ambiente virtual, execute:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Como testar

```powershell
python -m pytest -q
```

## Exemplos de perguntas
- Qual a quantidade disponível de PETG?
- Onde está armazenado o policarbonato?
- Existem divergências no estoque?
- Como devo proceder quando houver divergência de inventário?
- O que significa acuracidade de estoque?
- Qual o endereço do produto XYZ? *(deve informar que não encontrou)*

## Estrutura do projeto

```text
LogiAssist-AI/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── estoque.csv
│   ├── inventario.csv
│   ├── procedimentos.json
│   └── indicadores.json
├── docs/
│   ├── 01-documentacao-agente.md
│   ├── 02-base-conhecimento.md
│   ├── 03-prompts.md
│   ├── 04-aplicacao.md
│   ├── 05-avaliacao-metricas.md
│   └── 06-pitch.md
├── src/
│   ├── __init__.py
│   ├── app.py
│   └── assistant.py
└── tests/
    └── test_assistant.py
```

## Limitações e próximos passos
Esta primeira versão utiliza busca por palavras-chave e regras determinísticas. Ela não é, ainda, um modelo generativo nem substitui a validação humana. Evoluções possíveis:
- integrar um LLM via API com recuperação de contexto (RAG);
- importar dados autorizados de WMS/ERP;
- criar controle de acesso e trilha de auditoria;
- incluir histórico persistente e indicadores de uso;
- ampliar a bateria de testes com perguntas reais.

## Privacidade e segurança
Não coloque dados pessoais, dados confidenciais de empresas, credenciais ou chaves de API no repositório. Utilize dados fictícios ou anonimizados e mantenha segredos em variáveis de ambiente.

## Autor
Projeto de estudo e portfólio — Assistente Virtual com Inteligência Artificial | DIO.
