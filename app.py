"""Insurance — Aplicação Web para Análise de Dados.

Projeto didático em Streamlit + Pandas + Plotly Express:
Consulta, Cadastro e Dashboard sobre a base Insurance.
"""
import os
import uuid

import pandas as pd
import plotly.express as px
import streamlit as st

CSV_PATH = os.path.join("dados", "insurance.csv")

REGIOES = ["southwest", "southeast", "northwest", "northeast"]
SEXOS = ["female", "male"]
FUMANTE = ["yes", "no"]


def limpar_charges(serie: pd.Series) -> pd.Series:
    """Remove pontos indevidos da coluna charges e converte para número.

    O arquivo de origem armazena os valores com pontos de milhar
    sobrepostos ao separador decimal original (ex.: "2.198.447.061"),
    o que impede a leitura direta como número. Aqui os pontos são
    removidos e o valor passa a ser tratado como inteiro.
    """
    return serie.astype(str).str.replace(".", "", regex=False).astype(float)


def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH)

    if "id" not in df.columns:
        # Migração única: limpa os pontos indevidos de "charges" e cria o id.
        # Depois dessa primeira gravação, o CSV já fica com valores corretos
        # e não deve passar por limpar_charges() novamente.
        df["charges"] = limpar_charges(df["charges"])
        df["id"] = [str(uuid.uuid4()) for _ in range(len(df))]
        salvar_dados(df)

    return df


def salvar_dados(df: pd.DataFrame) -> None:
    """Grava o DataFrame em CSV de forma segura.

    Escreve primeiro em um arquivo temporário (dados/insurance.csv.tmp)
    e só então substitui o arquivo definitivo. Isso evita deixar um
    arquivo corrompido caso a gravação seja interrompida no meio.
    """
    caminho_temporario = CSV_PATH + ".tmp"
    df.to_csv(caminho_temporario, index=False)
    os.replace(caminho_temporario, CSV_PATH)


st.set_page_config(page_title="Insurance", page_icon="📊", layout="wide")

if "confirmar_exclusao_id" not in st.session_state:
    st.session_state["confirmar_exclusao_id"] = None

df = carregar_dados()

st.sidebar.title("Insurance")
pagina = st.sidebar.radio("Menu", ["Consulta", "Cadastro", "Dashboard"])


if pagina == "Consulta":
    st.title("Consulta de registros")

    col1, col2 = st.columns(2)
    regiao_filtro = col1.multiselect("Região", REGIOES, default=REGIOES)
    fumante_filtro = col2.selectbox("Condição de fumante", ["Todos"] + FUMANTE)

    df_filtrado = df[df["region"].isin(regiao_filtro)]
    if fumante_filtro != "Todos":
        df_filtrado = df_filtrado[df_filtrado["smoker"] == fumante_filtro]

    st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Editar ou excluir um registro")

    if df_filtrado.empty:
        st.info("Nenhum registro para os filtros selecionados.")
    else:
        opcoes_id = df_filtrado["id"].tolist()
        id_selecionado = st.selectbox(
            "Selecione o registro pelo id",
            opcoes_id,
            format_func=lambda i: f"{i[:8]}… — idade {df.loc[df['id'] == i, 'age'].iloc[0]}, "
            f"região {df.loc[df['id'] == i, 'region'].iloc[0]}",
        )
        registro = df.loc[df["id"] == id_selecionado].iloc[0]

        with st.form("form_edicao"):
            nova_idade = st.number_input("Idade", min_value=0, max_value=120, value=int(registro["age"]))
            novo_sexo = st.selectbox("Sexo", SEXOS, index=SEXOS.index(registro["sex"]))
            novo_imc = st.number_input("IMC", min_value=0.0, value=float(registro["bmi"]))
            novos_dependentes = st.number_input("Dependentes", min_value=0, value=int(registro["children"]))
            novo_fumante = st.selectbox("Fumante", FUMANTE, index=FUMANTE.index(registro["smoker"]))
            nova_regiao = st.selectbox("Região", REGIOES, index=REGIOES.index(registro["region"]))
            novo_custo = st.number_input("Custo médico (charges)", min_value=0.0, value=float(registro["charges"]))

            if st.form_submit_button("Salvar alterações"):
                df.loc[df["id"] == id_selecionado, ["age", "sex", "bmi", "children", "smoker", "region", "charges"]] = [
                    nova_idade, novo_sexo, novo_imc, novos_dependentes, novo_fumante, nova_regiao, novo_custo,
                ]
                salvar_dados(df)
                st.success("Registro atualizado com sucesso.")
                st.rerun()

        st.write("")
        if st.session_state["confirmar_exclusao_id"] != id_selecionado:
            if st.button("Excluir este registro"):
                st.session_state["confirmar_exclusao_id"] = id_selecionado
                st.rerun()
        else:
            st.warning("Tem certeza que deseja excluir este registro? Essa ação não pode ser desfeita.")
            col_sim, col_nao = st.columns(2)
            if col_sim.button("Sim, excluir"):
                df = df[df["id"] != id_selecionado]
                salvar_dados(df)
                st.session_state["confirmar_exclusao_id"] = None
                st.success("Registro excluído com sucesso.")
                st.rerun()
            if col_nao.button("Cancelar"):
                st.session_state["confirmar_exclusao_id"] = None
                st.rerun()


elif pagina == "Cadastro":
    st.title("Cadastro de novo registro")

    with st.form("form_cadastro", clear_on_submit=True):
        idade = st.number_input("Idade", min_value=0, max_value=120, value=30)
        sexo = st.selectbox("Sexo", SEXOS)
        imc = st.number_input("IMC", min_value=0.0, value=25.0)
        dependentes = st.number_input("Dependentes", min_value=0, value=0)
        fumante = st.selectbox("Fumante", FUMANTE)
        regiao = st.selectbox("Região", REGIOES)
        custo = st.number_input("Custo médico (charges)", min_value=0.0, value=0.0)

        if st.form_submit_button("Cadastrar"):
            novo_registro = pd.DataFrame([{
                "age": idade,
                "sex": sexo,
                "bmi": imc,
                "children": dependentes,
                "smoker": fumante,
                "region": regiao,
                "charges": custo,
                "id": str(uuid.uuid4()),
            }])
            df = pd.concat([df, novo_registro], ignore_index=True)
            salvar_dados(df)
            st.success("Registro cadastrado com sucesso.")


elif pagina == "Dashboard":
    st.title("Dashboard")

    st.subheader("Valor médio cobrado por região")
    media_regiao = df.groupby("region", as_index=False)["charges"].mean()
    fig_regiao = px.bar(media_regiao, x="region", y="charges", labels={"region": "Região", "charges": "Custo médio"})
    st.plotly_chart(fig_regiao, use_container_width=True)

    st.subheader("Distribuição dos valores cobrados por condição de fumante")
    fig_fumante = px.box(df, x="smoker", y="charges", labels={"smoker": "Fumante", "charges": "Custo médico"})
    st.plotly_chart(fig_fumante, use_container_width=True)
