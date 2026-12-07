# 4. Aplicação funcional

## Interface
A aplicação foi construída com Streamlit e possui três áreas:
1. **Assistente:** chat com perguntas em linguagem natural.
2. **Dados da base:** tabelas de estoque e inventário.
3. **Avaliação:** execução de seis perguntas de teste e exibição do resultado.

## Fluxo de uma pergunta
1. Usuário envia uma pergunta.
2. A aplicação normaliza o texto.
3. O mecanismo identifica consulta a produto, procedimento, indicador ou divergência.
4. A lógica consulta os CSV/JSON locais.
5. A resposta apresenta fonte e próxima ação.
6. Quando não há evidência, o sistema informa a limitação.

## Executar localmente
Consulte o README para os comandos de instalação e execução.

## Decisão técnica
A primeira entrega prioriza rastreabilidade e previsibilidade. A busca por palavras-chave é simples, porém auditável. Uma camada de LLM/RAG pode ser adicionada após a validação da base e dos casos de teste.
