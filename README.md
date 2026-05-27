# Análise de Dados do E-commerce Brasileiro da Olist

Projeto de análise exploratória de dados utilizando Python, Pandas, Matplotlib e Seaborn, com foco em entender o desempenho financeiro e logístico das categorias de produtos do e-commerce brasileiro da Olist.

O projeto foi desenvolvido a partir do dataset **Brazilian E-Commerce Public Dataset by Olist**, com o objetivo de limpar os dados, criar métricas relevantes, analisar padrões e gerar insights de negócio.

---

## Objetivo do projeto

O objetivo principal deste projeto é responder perguntas de negócio relacionadas a vendas, faturamento, volume de pedidos, tempo de entrega e atrasos.

As análises foram divididas em duas frentes:

- **Análise financeira:** considera apenas pedidos entregues, pois pedidos cancelados podem ter sido reembolsados e não devem compor o faturamento.
- **Análise logística:** considera todos os pedidos da base limpa, pois pedidos cancelados também podem indicar impactos operacionais no processo de entrega.

---

## Perguntas de negócio

1. Quais categorias geram maior faturamento?
2. Quais categorias possuem maior volume de vendas?
3. Quais categorias demoram mais para serem entregues?
4. Quais categorias apresentam maior percentual de atraso?
5. As categorias mais importantes financeiramente também apresentam problemas logísticos?
6. Como o faturamento evoluiu ao longo do tempo?
7. Como a quantidade de pedidos evoluiu ao longo do tempo?

---

## Tecnologias utilizadas

- Python
- Pandas
- Matplotlib
- Seaborn
- Ambiente Spyder

---

## Como executar o projeto

### 1. Clone este repositório

```bash
git clone https://github.com/GeoPorto/olist-ecommerce-analysis.git
```

### 2. Acesse a pasta do projeto

```bash
cd olist-ecommerce-analysis
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Execute o script

```bash
python scripts/analise_olist.py
```

---

## Bibliotecas necessárias

Arquivo `requirements.txt` sugerido:

```text
pandas
matplotlib
seaborn
```

---

##  Resumo das etapas da análise

### 1. Importação das bibliotecas

```python
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
```

### 2. Carregamento dos dados

```python
dataset_olist = pd.read_csv(
    'data/dataset_olist.csv',
    sep=',',
    decimal='.',
    index_col=0
)
```

### 3. Entendimento inicial da base

```python
dataset_olist.info()

print(dataset_olist.isnull().sum())
print(dataset_olist.duplicated().sum())
```

Essa etapa permite verificar a estrutura da base, os tipos das variáveis, valores ausentes e possíveis registros duplicados.

### 4. Limpeza dos dados

```python
dataset_olist_limpo = dataset_olist.dropna().drop_duplicates()
```

No contexto deste projeto, a remoção de valores nulos e duplicados foi aplicada após a verificação de que a base não apresentava problemas relevantes para a análise proposta.

### 5. Conversão das colunas de data

```python
colunas_datas = [
    'order_purchase_timestamp',
    'order_approved_at',
    'order_delivered_carrier_date',
    'order_delivered_customer_date',
    'order_estimated_delivery_date'
]

for coluna in colunas_datas:
    dataset_olist_limpo[coluna] = pd.to_datetime(
        dataset_olist_limpo[coluna]
    )
```

A conversão para `datetime` permite trabalhar com cálculos de tempo, como tempo de entrega, atraso e evolução mensal.

### 6. Criação da métrica de tempo de entrega

```python
dataset_olist_limpo['tempo_entrega'] = (
    dataset_olist_limpo['order_delivered_customer_date']
    - dataset_olist_limpo['order_purchase_timestamp']
).dt.days
```

A métrica `tempo_entrega` representa a diferença, em dias, entre a data da compra e a data de entrega ao cliente.

### 7. Criação da métrica de valor total

```python
dataset_olist_limpo['valor_total'] = (
    dataset_olist_limpo['price'] + dataset_olist_limpo['freight_value']
)
```

A métrica `valor_total` representa o valor pago pelo cliente considerando preço do produto e frete.

### 8. Criação das métricas de atraso e adiantamento

```python
dataset_olist_limpo['diferenca_entrega'] = (
    dataset_olist_limpo['order_delivered_customer_date']
    - dataset_olist_limpo['order_estimated_delivery_date']
).dt.days

dataset_olist_limpo['dias_atraso'] = (
    dataset_olist_limpo['diferenca_entrega']
    .apply(lambda x: x if x > 0 else 0)
)

dataset_olist_limpo['dias_adiantados'] = (
    dataset_olist_limpo['diferenca_entrega']
    .apply(lambda x: abs(x) if x < 0 else 0)
)

dataset_olist_limpo['entrega_atrasada'] = (
    dataset_olist_limpo['dias_atraso'] > 0
)

dataset_olist_limpo['entrega_adiantada'] = (
    dataset_olist_limpo['dias_adiantados'] > 0
)

dataset_olist_limpo = dataset_olist_limpo.drop(
    columns=['diferenca_entrega']
)
```

Foram criadas duas métricas principais:

- `dias_atraso`: quantidade de dias de atraso. Quando não há atraso, o valor é 0.
- `dias_adiantados`: quantidade de dias de entrega antecipada. Quando não há adiantamento, o valor é 0.

Também foram criadas flags booleanas para identificar entregas atrasadas e adiantadas.

---

## Separação entre métricas financeiras e logísticas

Para evitar distorções no faturamento, foi criada uma base contendo apenas pedidos entregues.

```python
dataset_entregue = dataset_olist_limpo[
    dataset_olist_limpo['order_status'] == 'delivered'
].copy()
```

Pedidos cancelados não foram considerados nas métricas financeiras, pois podem ter sido reembolsados. Porém, foram mantidos nas métricas logísticas, pois podem indicar impactos no processo operacional.

---

## Indicadores financeiros por categoria

```python
estatisticas_financeiras_categoria = (
    dataset_entregue
    .groupby('product_category_name')
    .agg(
        quantidade_vendas=('order_id', 'count'),
        faturamento=('price', 'sum'),
        valor_total=('valor_total', 'sum'),
        preco_medio=('price', 'mean'),
        frete_medio=('freight_value', 'mean')
    )
    .sort_values('faturamento', ascending=False)
)
```

Indicadores criados:

- `quantidade_vendas`: quantidade de pedidos por categoria;
- `faturamento`: soma dos preços dos produtos;
- `valor_total`: soma do preço do produto com o frete;
- `preco_medio`: preço médio dos produtos;
- `frete_medio`: valor médio do frete.

---

## Indicadores logísticos por categoria

```python
estatisticas_logisticas_categoria = (
    dataset_olist_limpo
    .groupby('product_category_name')
    .agg(
        tempo_medio_entrega=('tempo_entrega', 'mean'),
        atraso_medio=('dias_atraso', 'mean'),
        adiantamento_medio=('dias_adiantados', 'mean'),
        percentual_atraso=('entrega_atrasada', 'mean'),
        percentual_adiantamento=('entrega_adiantada', 'mean')
    )
    .assign(
        percentual_atraso=lambda x: (
            x['percentual_atraso'] * 100
        ).round(2),
        percentual_adiantamento=lambda x: (
            x['percentual_adiantamento'] * 100
        ).round(2)
    )
    .sort_values('percentual_atraso', ascending=False)
)
```

Indicadores criados:

- `tempo_medio_entrega`: tempo médio de entrega em dias;
- `atraso_medio`: média de dias de atraso;
- `adiantamento_medio`: média de dias de entrega antecipada;
- `percentual_atraso`: percentual de pedidos com atraso;
- `percentual_adiantamento`: percentual de pedidos entregues antes do prazo.

---

## Visualizações e análises

### 1. Top 10 categorias por faturamento

```python
top_faturamento = (
    estatisticas_financeiras_categoria
    .sort_values('faturamento', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15, 9))

sns.barplot(
    data=top_faturamento,
    x='faturamento',
    y='product_category_name',
    color='#3f5d8f'
)

plt.title('Top 10 Categorias por Faturamento')
plt.xlabel('Faturamento')
plt.ylabel('Categoria')
plt.tight_layout()
plt.show()
```

![Top 10 categorias por faturamento](imagens/grafico_1.png)

### 2. Top 10 categorias por quantidade de vendas

```python
top_vendas = (
    estatisticas_financeiras_categoria
    .sort_values('quantidade_vendas', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15, 9), dpi=600)

sns.barplot(
    data=top_vendas,
    x='quantidade_vendas',
    y='product_category_name',
    color='#3f5d8f'
)

plt.title('Top 10 Categorias por Quantidade de Vendas')
plt.xlabel('Quantidade de vendas')
plt.ylabel('Categoria')
plt.tight_layout()
plt.show()
```

![Top 10 categorias por quantidade de vendas](imagens/grafico_2.png)

### 3. Top 10 categorias por tempo médio de entrega

```python
top_tempo_entrega = (
    estatisticas_logisticas_categoria
    .sort_values('tempo_medio_entrega', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15, 9), dpi=600)

sns.barplot(
    data=top_tempo_entrega,
    x='tempo_medio_entrega',
    y='product_category_name',
    color='#3f5d8f'
)

plt.title('Top 10 Categorias por Tempo Médio de Entrega')
plt.xlabel('Tempo médio de entrega (dias)')
plt.ylabel('Categoria')
plt.tight_layout()
plt.show()
```

![Top 10 categorias por tempo médio de entrega](imagens/grafico_3.png)

### 4. Top 10 categorias por percentual de atraso

```python
top_atraso = (
    estatisticas_logisticas_categoria
    .sort_values('percentual_atraso', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15, 9), dpi=600)

sns.barplot(
    data=top_atraso,
    x='percentual_atraso',
    y='product_category_name',
    color='#3f5d8f'
)

plt.title('Top 10 Categorias por Percentual de Atraso')
plt.xlabel('Percentual de atraso (%)')
plt.ylabel('Categoria')
plt.tight_layout()
plt.show()
```

![Top 10 categorias por percentual de atraso](imagens/grafico_4.png)

### 5. Relação entre faturamento e percentual de atraso

```python
analise_categoria = estatisticas_financeiras_categoria.join(
    estatisticas_logisticas_categoria,
    how='inner'
)

plt.figure(figsize=(15, 9), dpi=600)

sns.scatterplot(
    data=analise_categoria,
    x='faturamento',
    y='percentual_atraso',
    color='#3f5d8f'
)

plt.title('Relação entre Faturamento e Percentual de Atraso')
plt.xlabel('Faturamento')
plt.ylabel('Percentual de atraso (%)')
plt.tight_layout()
plt.show()
```

![Relação entre faturamento e atraso](imagens/grafico_5.png)

### 6. Evolução do faturamento ao longo do tempo

```python
vendas_tempo = (
    dataset_entregue
    .groupby('month/year_of_purchase')
    .agg(
        quantidade_pedidos=('order_id', 'count'),
        faturamento=('price', 'sum')
    )
    .reset_index()
)

vendas_tempo['month/year_of_purchase'] = pd.to_datetime(
    vendas_tempo['month/year_of_purchase'],
    format='%B-%Y'
)

plt.figure(figsize=(12, 6), dpi=600)

sns.lineplot(
    data=vendas_tempo,
    x='month/year_of_purchase',
    y='faturamento',
    marker='o',
    color='#3f5d8f'
)

plt.title('Evolução do Faturamento ao Longo do Tempo')
plt.xlabel('Mês')
plt.ylabel('Faturamento')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

![Evolução do faturamento](imagens/grafico_6.png)

### 7. Evolução da quantidade de pedidos ao longo do tempo

```python
plt.figure(figsize=(12, 6), dpi=600)

sns.lineplot(
    data=vendas_tempo,
    x='month/year_of_purchase',
    y='quantidade_pedidos',
    marker='o',
    color='#3f5d8f'
)

plt.title('Evolução da Quantidade de Pedidos ao Longo do Tempo')
plt.xlabel('Mês')
plt.ylabel('Quantidade de pedidos')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

![Evolução da quantidade de pedidos](imagens/grafico_7.png)

---

## Principais insights

- As categorias `beleza_saude`, `relogios_presentes` e `cama_mesa_banho` concentraram os maiores faturamentos da base analisada.
- A categoria `cama_mesa_banho` liderou em quantidade de vendas, mas não em faturamento, indicando que volume de pedidos não necessariamente representa maior receita.
- Categorias como `moveis_escritorio`, `artigos_de_natal` e `seguros_e_servicos` apresentaram maiores tempos médios de entrega, sugerindo possível maior complexidade logística.
- As categorias `casa_conforto_2`, `moveis_colchao_e_estofado` e `audio` apresentaram os maiores percentuais de atraso.
- A análise entre faturamento e percentual de atraso não indicou correlação direta forte: categorias com maior faturamento mantiveram percentuais de atraso moderados, enquanto alguns maiores atrasos ocorreram em categorias de menor faturamento.
- O faturamento e a quantidade de pedidos cresceram de forma consistente entre 2016 e 2018, sugerindo expansão da operação no período analisado.

---

## Conclusão

Este projeto demonstrou um processo completo de análise exploratória de dados, passando por:

- carregamento e inspeção da base;
- limpeza e preparação dos dados;
- conversão de variáveis temporais;
- criação de métricas financeiras e logísticas;
- agrupamento e cálculo de KPIs por categoria;
- visualização dos dados com gráficos;
- interpretação de resultados para apoio à tomada de decisão.

A análise permite identificar categorias relevantes do ponto de vista financeiro e categorias que apresentam possíveis desafios logísticos, contribuindo para uma visão mais estratégica da operação do e-commerce.

---

## Recomendações de negócio

- Monitorar categorias com alto percentual de atraso, mesmo quando possuem baixo faturamento, para evitar impacto negativo na experiência do cliente.
- Priorizar melhorias logísticas em categorias que combinam alto faturamento e atraso moderado, pois representam maior impacto financeiro.
- Investigar categorias com maior tempo médio de entrega para identificar possíveis gargalos relacionados a peso, dimensão, localização dos vendedores ou transporte.
- Acompanhar sazonalidade de pedidos e faturamento, especialmente nos períodos de maior crescimento observados entre 2017 e 2018.

---

## Fonte dos dados

Dataset utilizado:

**Brazilian E-Commerce Public Dataset by Olist**  
Disponível em: https://www.kaggle.com/datasets/enzoschitini/brazilian-e-commerce-public-dataset-by-olist
