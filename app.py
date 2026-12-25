import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Comparador de Imóveis",
    page_icon="🏠",
    layout="wide"
)


st.title("🏠 Sistema Comparador de Imóveis")
st.write("Compare preços e características de imóveis.")

dados = {
    "Imóvel": [
        "Casa Centro",
        "Apartamento Jardim",
        "Casa Vila",
        "Apartamento Novo"
    ],
    "Cidade": [
        "Taquaritinga",
        "Taquaritinga",
        "Araraquara",
        "Ribeirão Preto"
    ],
    "Preço": [
        350000,
        280000,
        420000,
        390000
    ],
    "Área": [
        120,
        75,
        150,
        90
    ],
    "Quartos": [3, 2, 3, 2]
}

df = pd.DataFrame(dados)

arquivo = st.file_uploader(
    "Impotar imóvel em csv",
    type=["csv"]

)

if arquivo is not None:
    try:
        df = pd.read_csv(arquivo, sep=None, engine="python")
        colunas = ["Imóvel", "Cidade", "Preço", "Área", "Quartos"]

        if not all(c in df.columns for c in colunas):
            st.error("O CSV precisa conter: " + ", ".join(colunas))
            st.stop()

        for coluna in ["Preço", "Área", "Quartos"]:
            df[coluna] = pd.to_numeric(df[coluna], errors="coerce")

    except Exception as erro:
        st.error(f"Erro ao importar CSV: {erro}")
        st.stop()

df = df.dropna(subset=["Preço", "Área", "Quartos"]).copy()
df = df[(df["Preço"] >= 0) & (df["Área"] > 0)]

if df.empty:
    st.warning("Nenhum imóvel válido disponível.")
    st.stop()

df["Preço por m²"] = df["Preço"] / df["Área"]

st.sidebar.header("Filtros")

cidades = sorted(df["Cidade"].dropna().unique().tolist())

cidade = st.sidebar.multiselect(
    "Cidade",
    cidades,
    default=cidades
)

preco_maximo = float(df["Preço"].max())

preco = st.sidebar.number_input(
    "Preço máximo (R$)",
    min_value=0.0,
    value=preco_maximo
)

df_filtrado = df[
    (df["Cidade"].isin(cidade)) &
    (df["Preço"] <= preco)
].copy()

st.subheader("📋 Imóveis disponíveis")

st.dataframe(df_filtrado, hide_index=True)

if df_filtrado.empty:
    st.info("Nenhum imóvel encontrado com esses filtros.")
    st.stop()


col1, col2, col3 = st.columns(3)

col1.metric("Total de imóveis", len(df_filtrado))

col2.metric(
    "Preço médio",
    f"R$ {df_filtrado['Preço'].mean():,.2f}"
)

col3.metric(
    "Preço médio por m²",
    f"R$ {df_filtrado['Preço por m²'].mean():,.2f}"
)

st.subheader("⚖️ Comparar imóveis")

opcoes = df_filtrado.index.tolist()

selecionados = st.multiselect(
    "Selecione os imóveis para comparar",
    options=opcoes,
    format_func=lambda i: f"{df_filtrado.loc[i, 'Imóvel']} (#{i})"
)

if selecionados:
    comparacao = df_filtrado.loc[selecionados]

    st.dataframe(comparacao, hide_index=True)

    st.subheader("📊 Comparação de preços")

    grafico = comparacao.set_index("Imóvel")[["Preço"]]

    st.bar_chart(grafico)

    st.subheader("📐 Comparação por m²")

    grafico_m2 = comparacao.set_index("Imóvel")[["Preço por m²"]]

    st.bar_chart(grafico_m2)


if selecionados:
    ranking = comparacao.copy()
else:
    ranking = df_filtrado.copy()

csv = ranking.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    "📥 Baixar comparação CSV",
    data=csv,
    file_name="comparacao_imoveis.csv",
    mime="text/csv"
)
