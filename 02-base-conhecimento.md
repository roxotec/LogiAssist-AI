# 2. Base de conhecimento

A base inicial é pequena, local e composta por arquivos CSV e JSON.

| Arquivo | Conteúdo | Uso |
|---|---|---|
| `data/estoque.csv` | SKU, produto, saldo sistêmico, endereço e estoque mínimo | Consultas de produto |
| `data/inventario.csv` | Saldo do sistema e quantidade física contada | Análise de divergências |
| `data/procedimentos.json` | Procedimentos operacionais e termos de busca | Orientações passo a passo |
| `data/indicadores.json` | Conceitos, fórmulas e observações de KPIs | Consulta de indicadores |

## Regras de qualidade
- SKU deve ser único na tabela de estoque.
- Quantidades devem ser numéricas e não negativas.
- Endereço deve seguir o padrão definido pela operação.
- A data da contagem deve ser registrada.
- Divergência é calculada como `quantidade_fisica - quantidade_sistema`.
- A base deve ter responsável e frequência de atualização quando migrar para uso real.

## Limitações
A busca da primeira versão é baseada em correspondência textual simples. Ela não compreende sinônimos complexos nem substitui uma camada de recuperação semântica. Os exemplos não representam dados de uma empresa real.
