import streamlit as st
import pandas as pd
import plotly.express as px
import pycountry

#Criar o layout do site
st.set_page_config(
    page_title = 'Dashboard dos Salários na Área de Dados', #Definir o título do site
    page_icon = '📚',                                  #Definir o ícone que aparecerá quando carregarmos o site.
    layout = 'wide'                                    #Dimensão do site.
)

#Carregar a base de dados
df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

#Criando o sistema de filtragem
st.sidebar.header("🔍 Filtros") #Corpo dos filtros e seu nome.

#Filtragem-> Anos
anos_disponiveis = sorted(df['ano'].unique()) #sorted-> organizar os valores do dataframe.
anos_selecionados = st.sidebar.multiselect('Ano', anos_disponiveis, default=anos_disponiveis)
#sidebar-> opção de escolha de cada um dos anos
#multiselect-> pode escolher mais de um.
#'Ano'-> Nome do Filtro.
#default-> Permite retirar os filtros no momento.

#Filtragem-> Senioridade
senioridade_disponiveis = sorted(df['senioridade'].unique())
senioridade_selecionados = st.sidebar.multiselect('Senioridade', senioridade_disponiveis, default=senioridade_disponiveis)

#Filtragem-> Contratos
contratos_disponiveis = sorted(df['contrato'].unique())
contratos_selecionados = st.sidebar.multiselect('Tipo de Contrato', contratos_disponiveis, default=contratos_disponiveis)

#Filtragem-> Tamanho da Empresa
tamanhos_disponiveis = sorted(df['tamanho_empresa'].unique())
tamanhos_selecionados = st.sidebar.multiselect('Tamanho da Empresa', tamanhos_disponiveis, default=tamanhos_disponiveis)

#Filtragem do DataFrame (Deixá-lo atualizado a cada alteração na filtragem)
df_filtrado = df[
    (df['ano'].isin(anos_selecionados)) &
    (df['senioridade'].isin(senioridade_selecionados)) &
    (df['contrato'].isin(contratos_selecionados)) &
    (df['tamanho_empresa'].isin(tamanhos_selecionados))
]
#'(df['ano'].isin(anos_selecionados))' -> pegar só os anos_selecionados da coluna ano.
#'isin' é usado para checar se os valores de uma coluna estão contidos em uma lista de interesse.

#Conteúdo Principal
st.title('📍Dashboard de Análise de Salários na Área de Dados')
st.markdown ('Explore os dados salariais na área de dados nos últimos anos. Utilize os filtros à esquerda para refinar sua análise.')
#markdown-> breve descrição.

# Métricas Principais (KPIs)
st.subheader("Métricas gerais (Salário anual em USD)") #'subheader'-> Subtítulo

if not df_filtrado.empty:       #Verifica se o dataframe não está vazio.
    salario_medio = df_filtrado['usd'].mean()   #Calcula-se a média do salário da filtragem
    salario_maximo = df_filtrado['usd'].max()   #Retorna o valor máximo da filtragem
    total_registros = df_filtrado.shape[0]      #'shape[0]' pega o número total de linhas que restam após o filtro.
    cargo_mais_frequente = df_filtrado["cargo"].mode()[0]   #'mode()[0]' retorna a primeira moda dos valores

#Caso o DataFrame esteja vazio
else:
    salario_medio, salario_mediano, salario_maximo, total_registros, cargo_mais_comum = 0, 0, 0, ""

#Criação de 4 colunas para melhor visualização dos dados
col1, col2, col3, col4, = st.columns(4)
#'metric' é um componente visual do Streamlit que mostra um valor destacado.
col1.metric("Salário médio", f"${salario_medio:,.0f}")  #mostra o valor formatado em dólares sem casas decimais com separador de milhar.
col2.metric("Salário máximo", f"${salario_maximo:,.0f}")
col3.metric("Total de registros", f"{total_registros:,}")
col4.metric("Cargo mais frequente", cargo_mais_frequente)

#Insere uma linha horizontal para separar visualmente seções da interface.
st.markdown("---")

# Análises Visuais com Plotly
st.subheader("Gráficos")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filtrado.empty: #Se o df não estiver vazio
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index() #nlargest(10)-> retorna os n maiores valores de uma coluna ou Series.
        grafico_cargos = px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h', #Orientação-> Horizontal (as barras crescerão para direita)
            title="Top 10 cargos por salário médio",
            labels={'usd': 'Média salarial anual (USD)', 'cargo': ''}
        )

        #Melhora a visualização do dashboard. 
        #title_x=0.1-> Move o título para direita.
       #yaxis → configurações do eixo Y.
       #categoryorder → define como as categorias (nomes, rótulos) serão ordenadas.
        #total ascending' → significa que as categorias serão ordenadas de acordo com o valor total associado a cada uma, em ordem crescente (do menor para o maior).
        grafico_cargos.update_layout(title_x=0.1, yaxis={'categoryorder':'total ascending'})

        #Para conseguir reproduzir o gráfico do plotly no streamlit:
        st.plotly_chart(grafico_cargos, use_container_width=True)

    #Caso dê erro:
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")

with col_graf2:
    if not df_filtrado.empty:
        grafico_hist = px.histogram(  #Retorna um histograma
            df_filtrado,
            x='usd',
            nbins=30,  #Os dados serão exibidos em 30 intervalos.
            title="Distribuição de salários anuais",
            labels={'usd': 'Faixa salarial (USD)', 'count': ''}
        )

        #Mesma configuração do segundo, exceto que não há eixo y.
        grafico_hist.update_layout(title_x=0.1)
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not df_filtrado.empty:
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['tipo_trabalho', 'quantidade']
        grafico_remoto = px.pie(
            remoto_contagem,
            names='tipo_trabalho',
            values='quantidade',
            title='Proporção dos tipos de trabalho',
            hole=0.5
        )
        grafico_remoto.update_traces(textinfo='percent+label')
        grafico_remoto.update_layout(title_x=0.1)
        st.plotly_chart(grafico_remoto, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

#Converter ISO2 PARA ISO3 (Ex: BR para BRA)
def iso2_to_iso3(code):
    try:
        return pycountry.countries.get(alpha_2=code).alpha_3
    except:
        return None 
    
#Criar nova coluna com ISO_3:
    df_limpo['residencia_iso3'] = df_limpo['residencia'].apply(iso2_to_iso3)

with col_graf4:
    if not df_filtrado.empty:
        df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
        media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
        grafico_paises = px.choropleth(media_ds_pais, #choropleth-> Criar um mapa
            locations='residencia_iso3', #locations-> Países
            color='usd',#Define qual coluna do DataFrame será usada para colorir os países.
            color_continuous_scale='rdylgn', #escala de cor do mapa
            title='Salário médio de Cientista de Dados por país',
            labels={'usd': 'Salário médio (USD)', 'residencia_iso3': 'País'})
        grafico_paises.update_layout(title_x=0.1)
        st.plotly_chart(grafico_paises, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de países.")

#Tabela de Dados Detalhados
st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)