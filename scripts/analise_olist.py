# -*- coding: utf-8 -*-
"""
Created on Sat May 23 13:19:56 2026

@author: Geova
"""

#%% Imports

#import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#%% Ler o cvs (coluna 0 como index)

dataset_olist = pd.read_csv('data/dataset_olist.csv', sep=',', decimal='.', index_col=0) 

#%% Detalhes das variáveis

dataset_olist.info()

#%% Armazenar as categorias em um objeto separado e remover duplicatas (listar categorias)

categorias = dataset_olist['product_category_name'].drop_duplicates()

#%% Verificar se tem valores nulos e duplicados 

print(dataset_olist.isnull().sum())

print(dataset_olist.duplicated().sum())

#%% Limpeza: remover linhas nulas e duplicadas (neste caso não tem)

dataset_olist_limpo = dataset_olist.dropna().drop_duplicates()

#%% Detalhes das variáveis

dataset_olist_limpo.info()

#%% Converter as Datas para datetime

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

#%% Criar métrica de tempo de entrega (dias)

dataset_olist_limpo['tempo_entrega'] = (
    dataset_olist_limpo['order_delivered_customer_date']
    - dataset_olist_limpo['order_purchase_timestamp']
).dt.days

#%% Estatísticas da coluna preço 

print(dataset_olist_limpo['price'].describe())

# Variância
print(dataset_olist_limpo['price'].var())

#%% Estatísticas de preço, valor do frete e tempo de entrega

print(dataset_olist_limpo[['price', 'freight_value', 'tempo_entrega']].describe())

#%% Listar categorias com maior frequência

print(
    dataset_olist_limpo['product_category_name']
    .value_counts()
    .head(10)
)

#%% Estatísticas do preço agrupado por categoria

#soma
print(dataset_olist_limpo[['product_category_name', 'price']].groupby(by=['product_category_name']).sum())

#media
print(dataset_olist_limpo[['product_category_name', 'price']].groupby(by=['product_category_name']).mean())

#percentual das 3 categorias mais vendidas, agrupado por estado

maisVendidasPorEstado = dataset_olist_limpo[
        dataset_olist_limpo['product_category_name'].isin(
            dataset_olist_limpo['product_category_name'].value_counts().head(3).index
        )
    ].groupby('product_category_name')['seller_state'].value_counts(normalize=True).mul(100).round(2)


#%% Acrescentando uma coluna de valor total do pedido

dataset_olist_limpo['valor_total'] = (dataset_olist_limpo['price'] + dataset_olist_limpo['freight_value'])

#%% verificando outliers básicos

print(dataset_olist_limpo[['price', 'freight_value', 'tempo_entrega']].max())
print(dataset_olist_limpo[['price', 'freight_value', 'tempo_entrega']].min())


#%% calculando os dias atraso (considerando os cancelados)

#pedidos cancelados não contarão nas métricas financeiras, apenas nas de logística.
dataset_olist_limpo['diferenca_entrega'] = (
    dataset_olist_limpo['order_delivered_customer_date']
    - dataset_olist_limpo['order_estimated_delivery_date']
).dt.days

#dias atrasados e adiantados
dataset_olist_limpo['dias_atraso'] = (
    dataset_olist_limpo['diferenca_entrega']
    .apply(lambda x: x if x > 0 else 0)
)

dataset_olist_limpo['dias_adiantados'] = (
    dataset_olist_limpo['diferenca_entrega']
    .apply(lambda x: abs(x) if x < 0 else 0)
)

#flags de atraso e adiantamento
dataset_olist_limpo['entrega_atrasada'] = dataset_olist_limpo['dias_atraso'] > 0

dataset_olist_limpo['entrega_adiantada'] = dataset_olist_limpo['dias_adiantados'] > 0

#dropando a coluna diferença de entrega

dataset_olist_limpo = dataset_olist_limpo.drop(columns=['diferenca_entrega'])

#%%Tabela de pedidos entregues (para os cancelados não contarem no faturamento)

dataset_entregue = dataset_olist_limpo[
    dataset_olist_limpo['order_status'] == 'delivered'
].copy()

#%% Tabelas com os indicadores de desempenho (KPIs) agrupados por categoria

# KPIs financeiros - apenas pedidos entregues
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

# KPIs logísticos - todos os pedidos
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
        percentual_atraso=lambda x: (x['percentual_atraso'] * 100).round(2),
        percentual_adiantamento=lambda x: (x['percentual_adiantamento'] * 100).round(2)
    )
    .sort_values('percentual_atraso', ascending=False)
)

# Gráficos

#Perguntas:
#1 - Quais categorias geram maior faturamento? (gráfico 1)
#2 - Quais categorias possuem maior volume de vendas? (gráfico 2)
#3 - Quais categorias demoram mais para serem entregues? (gráfico 3)
#4 - Quais categorias apresentam maior percentual de atraso? (gráfico 4)
#5 - As categorias mais importantes financeiramente também apresentam problemas logísticos? (gráfico 5)
#6 - Como o faturamento evoluiu ao longo do tempo? (gráfico 6)
#7 - Como a quantidade de pedidos evoluiu ao longo do tempo? (gráfico 7)

#%%Gráfico 1

top_faturamento = (
    estatisticas_financeiras_categoria
    .sort_values('faturamento', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15,9), dpi=600)

sns.barplot(
    data=top_faturamento,
    x='faturamento',
    y='product_category_name',
    color = '#3f5d8f'
)

plt.title('Top 10 Categorias por Faturamento')
plt.xlabel('Faturamento')
plt.ylabel('Categoria')
plt.tight_layout()
plt.show()

#%%Gráfico 2

top_vendas = (
    estatisticas_financeiras_categoria
    .sort_values('quantidade_vendas', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15,9), dpi=600)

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

#%%Gráfico 3

top_tempo_entrega = (
    estatisticas_logisticas_categoria
    .sort_values('tempo_medio_entrega', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15,9), dpi=600)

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

#%%Gráfico 4

top_atraso = (
    estatisticas_logisticas_categoria
    .sort_values('percentual_atraso', ascending=False)
    .head(10)
    .reset_index()
)

plt.figure(figsize=(15,9), dpi=600)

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

#%%Gráfico 5

analise_categoria = estatisticas_financeiras_categoria.join(
    estatisticas_logisticas_categoria,
    how='inner'
)

plt.figure(figsize=(15,9), dpi=600)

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

#%%Gráfico 6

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

#%%Gráfico 7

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