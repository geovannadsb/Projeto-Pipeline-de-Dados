import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import boto3
from io import BytesIO

# --------------------------------------------------
# CONFIGURAÇÃO
# --------------------------------------------------

st.set_page_config(
    page_title="AirPulse | Monitoramento do Ar",
    page_icon=None,
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #e2e8f0;
}
[data-testid="stSidebar"] {
    background-color: #111a2e;
}
[data-testid="stMetric"] {
    background-color: #162238;
    padding: 17px;
    border-radius: 12px;
    border: 1px solid #263852;
}
h1, h2, h3 {
    color: #f8fafc;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LEITURA DOS DADOS REAIS DO MINIO
# --------------------------------------------------

@st.cache_data(ttl=60)
def carregar_dados():

    s3 = boto3.client(
        "s3",
        endpoint_url="http://minio:9000",
        aws_access_key_id=os.getenv("MINIO_ROOT_USER"),
        aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD")
    )

    bucket = "air-quality"
    prefixo = "processed/airquality/"

    # Busca todos os arquivos, mesmo quando existem
    # mais de 1.000 objetos no MinIO.
    paginador = s3.get_paginator("list_objects_v2")

    arquivos = []

    for pagina in paginador.paginate(
        Bucket=bucket,
        Prefix=prefixo
    ):
        arquivos.extend([
            obj["Key"]
            for obj in pagina.get("Contents", [])
            if obj["Key"].lower().endswith(".parquet")
        ])

    if not arquivos:
        raise Exception(
            "Nenhum arquivo Parquet encontrado no MinIO."
        )

    tabelas = []

    for arquivo in arquivos:

        objeto = s3.get_object(
            Bucket=bucket,
            Key=arquivo
        )

        tabela = pd.read_parquet(
            BytesIO(objeto["Body"].read())
        )

        tabelas.append(tabela)

    df = pd.concat(tabelas, ignore_index=True)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    colunas_numericas = [
        "CO",
        "NO2",
        "Temperature",
        "Relative_Humidity",
        "Absolute_Humidity"
    ]

    for coluna in colunas_numericas:
        df[coluna] = pd.to_numeric(
            df[coluna],
            errors="coerce"
        )

    df = df.dropna(subset=["timestamp"])

    return df.sort_values("timestamp")


# --------------------------------------------------
# CABEÇALHO E ATUALIZAÇÃO
# --------------------------------------------------

st.title(" AirPulse")
st.caption("Monitoramento e análise de qualidade do ar")

st.sidebar.title("AirPulse")
st.sidebar.caption("Painel de Engenharia de Dados")
st.sidebar.markdown("---")

if st.sidebar.button(
    "Atualizar dados",
    use_container_width=True
):
    carregar_dados.clear()
    st.rerun()

try:
    dados = carregar_dados()

except Exception as erro:
    st.error(
        f"Não foi possível carregar os dados do MinIO: {erro}"
    )
    st.stop()

st.sidebar.success("Dados carregados com sucesso")

# --------------------------------------------------
# FILTROS
# --------------------------------------------------

colunas_numericas = [
    "CO",
    "NO2",
    "Temperature",
    "Relative_Humidity",
    "Absolute_Humidity"
]

variavel = st.sidebar.selectbox(
    "Variável para análise",
    colunas_numericas,
    index=0
)

limite = st.sidebar.number_input(
    "Limite de alerta",
    min_value=0.0,
    value=8.0,
    step=0.5
)

inicio = dados["timestamp"].min().date()
fim = dados["timestamp"].max().date()

periodo = st.sidebar.date_input(
    "Período de análise",
    value=(inicio, fim),
    min_value=inicio,
    max_value=fim
)

if isinstance(periodo, (tuple, list)) and len(periodo) == 2:

    data_inicio, data_fim = periodo

    df = dados[
        (dados["timestamp"].dt.date >= data_inicio) &
        (dados["timestamp"].dt.date <= data_fim)
    ].copy()

else:
    df = dados.copy()

if df.empty:
    st.warning(
        "Não existem registros no período selecionado."
    )
    st.stop()

# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

valores = df[variavel].dropna()

if valores.empty:
    st.warning(
        "Não existem valores disponíveis para essa variável."
    )
    st.stop()

media = valores.mean()
maximo = valores.max()
minimo = valores.min()
total = len(df)

alertas = int((valores > limite).sum())

percentual_alertas = (
    (alertas / len(valores)) * 100
    if len(valores) > 0 else 0
)

st.markdown("### Visão geral")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total de registros",
    f"{total:,}".replace(",", ".")
)

c2.metric(
    f"Média de {variavel}",
    f"{media:.2f}"
)

c3.metric(
    "Valor máximo",
    f"{maximo:.2f}"
)

c4.metric(
    "Registros acima do limite",
    f"{alertas:,}".replace(",", "."),
    f"{percentual_alertas:.2f}% do total válido",
    delta_color="inverse"
)

st.markdown("---")

# --------------------------------------------------
# ABAS
# --------------------------------------------------

aba1, aba2, aba3, aba4 = st.tabs([
    "Monitoramento",
    "Exploração",
    "Eventos",
    "Arquitetura"
])

# --------------------------------------------------
# ABA 1 - MONITORAMENTO
# --------------------------------------------------

with aba1:

    st.subheader(f"Evolução de {variavel}")

    serie = (
        df.set_index("timestamp")[variavel]
        .resample("1h")
        .mean()
        .dropna()
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=serie.index,
        y=serie.values,
        mode="lines",
        name=variavel,
        line=dict(color="#22d3ee", width=2)
    ))

    fig.add_hline(
        y=limite,
        line_dash="dash",
        line_color="#fb7185",
        annotation_text="Limite de alerta"
    )

    fig.update_layout(
        title=f"{variavel} ao longo do tempo",
        xaxis_title="Data e hora",
        yaxis_title=variavel,
        template="plotly_dark"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Outras variáveis")

    a, b = st.columns(2)

    with a:

        fig = px.line(
            df,
            x="timestamp",
            y="Temperature",
            title="Temperatura ao longo do tempo"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with b:

        fig = px.line(
            df,
            x="timestamp",
            y="Relative_Humidity",
            title="Umidade relativa ao longo do tempo"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# --------------------------------------------------
# ABA 2 - EXPLORAÇÃO
# --------------------------------------------------

with aba2:

    st.subheader("Exploração dos dados")

    st.markdown("### Distribuição da variável selecionada")

    fig = px.histogram(
        df,
        x=variavel,
        nbins=40,
        title=f"Distribuição de {variavel}",
        color_discrete_sequence=["#22d3ee"]
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    a, b = st.columns(2)

    with a:

        amostra = df.sample(
            min(5000, len(df)),
            random_state=42
        )

        fig = px.scatter(
            amostra,
            x="Temperature",
            y="CO",
            color="NO2",
            title="Temperatura x CO",
            color_continuous_scale="Viridis"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with b:

        correlacao = df[colunas_numericas].corr()

        fig = px.imshow(
            correlacao,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            title="Matriz de correlação"
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Estatísticas descritivas")

    st.dataframe(
        df[colunas_numericas].describe().round(2),
        use_container_width=True
    )

    st.subheader("Tabela de registros")

    st.dataframe(
        df.sort_values(
            "timestamp",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Baixar dados em CSV",
        df.to_csv(index=False).encode("utf-8"),
        "airpulse_dados.csv",
        "text/csv"
    )

# --------------------------------------------------
# ABA 3 - EVENTOS
# --------------------------------------------------

with aba3:

    st.subheader("Central de alertas")

    eventos = df[
        df[variavel] > limite
    ].copy()

    if eventos.empty:

        st.success(
            "Nenhum registro ultrapassou o limite configurado."
        )

    else:

        st.warning(
            f"{len(eventos):,} registros ultrapassaram "
            f"o limite de {limite:.2f}."
        )

        st.metric(
            "Percentual de registros em alerta",
            f"{percentual_alertas:.2f}%"
        )

        eventos["Hora"] = eventos["timestamp"].dt.hour

        fig = px.histogram(
            eventos,
            x="Hora",
            nbins=24,
            title="Distribuição dos alertas por hora",
            labels={
                "Hora": "Hora do dia",
                "count": "Quantidade"
            },
            color_discrete_sequence=["#fb7185"]
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Registros que geraram alertas")

        st.dataframe(
            eventos.sort_values(
                "timestamp",
                ascending=False
            ).drop(columns=["Hora"]),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Baixar registros de alerta em CSV",
            eventos.drop(columns=["Hora"])
            .to_csv(index=False)
            .encode("utf-8"),
            "airpulse_alertas.csv",
            "text/csv"
        )

# --------------------------------------------------
# ABA 4 - ARQUITETURA
# --------------------------------------------------

with aba4:

    st.subheader("Arquitetura do projeto")

    st.code(
        "CSV → Kafka → Spark → MinIO (Parquet) → Streamlit",
        language="text"
    )

    st.markdown("""
    **Fluxo de processamento:**

    1. CSV: contém os dados originais de qualidade do ar.
    2. Kafka: recebe e distribui os registros.
    3. Spark: processa e transforma os dados.
    4. MinIO: armazena os resultados em formato Parquet.
    5. Streamlit: consulta os dados armazenados e apresenta
       indicadores e gráficos interativos.
    """)

    st.markdown("### Informações da base")

    st.write(
        f"Total de registros: {len(dados):,}"
    )

    st.write(
        f"Quantidade de colunas: {len(dados.columns)}"
    )

    st.write(
        f"Primeira leitura: {dados['timestamp'].min()}"
    )

    st.write(
        f"Última leitura: {dados['timestamp'].max()}"
    )

    st.write("Colunas disponíveis:")
    st.write(list(dados.columns))

st.markdown("---")

st.caption(
    "AirPulse | Projeto de Big Data — CEUB"
)

