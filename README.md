# Data Pilot

Painel de vendas em Python com duas telas, Painel e Conversa. O filtro de categoria vale para ambas. O pandas calcula as métricas, o Streamlit exibe os resultados e o Plotly mostra a evolução mensal e as cinco cidades com maior receita.

![Painel de vendas](docs/painel.png)

## Executar localmente

Use Python 3.11 ou 3.12. Abra um terminal na pasta do projeto e execute os comandos abaixo. No Windows, ative o ambiente com `.venv\Scripts\Activate.ps1` no PowerShell em vez de usar `source`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python vendas.py
python -m unittest
python -m streamlit run app.py
```

Abra o endereço local indicado pelo Streamlit. Sem chave, o chat reconhece palavras-chave. Pergunte sobre uma métrica por vez e use o seletor para filtrar. O modo local não interpreta períodos nem perguntas compostas.

## Ativar a IA

Crie uma chave em [OpenRouter](https://openrouter.ai/keys). Copie `.env.example` para `.env`, preencha OPENROUTER_API_KEY e mantenha OPENROUTER_MODEL=openrouter/free. Reinicie o app. O arquivo de credenciais está no .gitignore. Nunca publique a chave.

O serviço recebe a pergunta e as descrições das ferramentas. Evite dados pessoais na pergunta. O modelo seleciona a função. O agente valida o nome e os argumentos e monta a explicação com texto predefinido e o valor calculado em Python. Cada pergunta é independente. O modelo gratuito pode sofrer limites de uso. Ao trocar de modelo, confira o suporte a ferramentas.

## Dados e cálculos

O arquivo [sales.csv](sales.csv) foi obtido do [repositório namaca/data-pilot](https://github.com/namaca/data-pilot/blob/main/data/sales.csv). São 500 pedidos de 2025 em cinco categorias. Cada linha corresponde a um pedido com identificador único.

O script `vendas.py` converte datas no formato AAAA-MM-DD, padroniza os status, remove linhas repetidas e verifica conflitos de `pedido_id`. Neste arquivo, os 500 registros são distintos. A receita de cada linha é `quantidade × preco_unitario`. O arquivo [limpo.csv](limpo.csv) mantém as dez colunas de origem e acrescenta a receita, com ponto e vírgula como separador e vírgula decimal. Os cancelamentos permanecem na base para o cálculo da taxa.

As seis ferramentas usam a categoria atual e não recebem argumentos. Apenas a taxa de cancelamento inclui pedidos não concluídos.

| Função | Cálculo | Exemplo de pergunta |
|---|---|---|
| receita | Soma das receitas | Qual foi o faturamento? |
| pedidos | Contagem de pedidos | Quantos pedidos foram concluídos? |
| ticket | Receita ÷ pedidos | Qual o ticket médio? |
| clientes | Contagem de compradores distintos | Quantos clientes únicos compraram? |
| media_cliente | Receita ÷ clientes únicos | Qual a receita média por cliente? |
| cancelamento | Cancelados ÷ total de pedidos × 100 | Qual a taxa de cancelamento? |

## Melhorias e verificação

A receita por cliente agrupa compras recorrentes pelo comprador. Na base completa, R$ 653.416,96 divididos por 94 compradores dão R$ 6.951,24 por cliente. Os 295 pedidos concluídos resultam em ticket médio de R$ 2.214,97. Os 205 cancelamentos representam 41% dos 500 pedidos. O segundo gráfico compara as cinco cidades de maior receita na categoria selecionada.

A captura abaixo mostra a resposta em modo local. Os testes em test_vendas.py verificam os cálculos, o filtro por categoria e as chamadas de ferramentas com respostas simuladas da API.

![Conversa em modo local](docs/conversa.png)
