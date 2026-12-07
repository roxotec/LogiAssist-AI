# 5. Avaliação e métricas

## Plano de avaliação
A aplicação inclui casos de teste automatizados em `tests/test_assistant.py` e uma aba de avaliação no Streamlit.

| Caso | Resultado esperado |
|---|---|
| Consultar PETG | Saldo, endereço e contagem |
| Consultar policarbonato | Endereço cadastrado |
| Perguntar sobre divergências | Lista de SKUs divergentes |
| Perguntar procedimento de inventário | Etapas de recontagem e validação |
| Perguntar acuracidade | Definição e fórmula |
| Consultar SKU inexistente | Reconhecer ausência de informação |

## Métricas
- **Taxa de aprovação dos testes:** casos cujo status obtido coincide com o esperado / total de casos.
- **Fidelidade à fonte:** respostas com informação sustentada pelos arquivos consultados.
- **Taxa de abstenção correta:** perguntas sem evidência em que o agente reconhece que não sabe.
- **Clareza:** avaliação humana da facilidade de compreensão.
- **Utilidade:** avaliação humana sobre a adequação da próxima ação sugerida.

## Resultado inicial
A aba Avaliação executa seis cenários de demonstração. A taxa exibida verifica apenas se o status esperado foi retornado; não comprova, sozinha, precisão semântica ou qualidade operacional.

## Próxima rodada
Criar um conjunto maior de perguntas reais, incluindo erros de digitação, sinônimos, perguntas ambíguas e dados ausentes. Solicitar revisão de um profissional de logística e registrar falsos positivos e falsos negativos.
