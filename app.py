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


def campos_formulario(prefixo, atual=None):
    """Renderiza os campos do formulário de cadastro/edição.

    Compartilhado entre Cadastro e Edição para evitar duplicação de
    widgets: quando `atual` é informado, os campos já vêm preenchidos
    com os valores do registro selecionado. `prefixo` garante chaves
    únicas por formulário (e por registro, no caso da edição).
    """
    idade = st.number_input(
        "Idade", min_value=0, max_value=120,
        value=int(atual["age"]) if atual is not None else 30,
        key=f"{prefixo}_idade",
    )
    sexo = st.selectbox(
        "Sexo", SEXOS,
        index=SEXOS.index(atual["sex"]) if atual is not None else 0,
        key=f"{prefixo}_sexo",
    )
    imc = st.number_input(
        "IMC", min_value=0.0,
        value=float(atual["bmi"]) if atual is not None else 25.0,
        key=f"{prefixo}_imc",
    )
    dependentes = st.number_input(
        "Dependentes", min_value=0,
        value=int(atual["children"]) if atual is not None else 0,
        key=f"{prefixo}_dependentes",
    )
    fumante = st.selectbox(
        "Fumante", FUMANTE,
        index=FUMANTE.index(atual["smoker"]) if atual is not None else 0,
        key=f"{prefixo}_fumante",
    )
    regiao = st.selectbox(
        "Região", REGIOES,
        index=REGIOES.index(atual["region"]) if atual is not None else 0,
        key=f"{prefixo}_regiao",
    )
    custo = st.number_input(
        "Custo médico (charges)", min_value=0.0,
        value=float(atual["charges"]) if atual is not None else 0.0,
        key=f"{prefixo}_custo",
    )
    return {
        "age": idade,
        "sex": sexo,
        "bmi": imc,
        "children": dependentes,
        "smoker": fumante,
        "region": regiao,
        "charges": custo,
    }


st.set_page_config(page_title="Insurance", page_icon="📊", layout="wide")

if "acao_linha" not in st.session_state:
    st.session_state["acao_linha"] = None

df = carregar_dados()

st.sidebar.title("Insurance")
pagina = st.sidebar.radio("Menu", ["Consulta", "Cadastro", "Dashboard"])


if pagina == "Consulta":
    st.title("Consulta de registros")

    col1, col2 = st.columns(2)
    regiao_filtro = col1.multiselect("Região", REGIOES, default=REGIOES)
    fumante_filtro = col2.selectbox("Condição de fumante", ["Todos"] + FUMANTE)

    df_filtrado = df[df["region"].isin(regiao_filtro)].reset_index(drop=True)
    if fumante_filtro != "Todos":
        df_filtrado = df_filtrado[df_filtrado["smoker"] == fumante_filtro].reset_index(drop=True)

    if df_filtrado.empty:
        st.info("Nenhum registro para os filtros selecionados.")
    else:
        df_exibicao = df_filtrado.copy()
        df_exibicao["Editar"] = "Editar"
        df_exibicao["Remover"] = "Remover"

        def editar_linha():
            """Lê o clique no botão Editar e guarda o id do registro."""
            clique = st.session_state.get("clique_editar")
            if clique:
                id_linha = df_filtrado.iloc[clique["row"]]["id"]
                st.session_state["acao_linha"] = ("editar", id_linha)

        def remover_linha():
            """Lê o clique no botão Remover e guarda o id do registro."""
            clique = st.session_state.get("clique_remover")
            if clique:
                id_linha = df_filtrado.iloc[clique["row"]]["id"]
                st.session_state["acao_linha"] = ("remover", id_linha)

        st.dataframe(
            df_exibicao,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Editar": st.column_config.ButtonColumn(
                    "Editar", on_click=editar_linha, key="clique_editar",
                ),
                "Remover": st.column_config.ButtonColumn(
                    "Remover", on_click=remover_linha, key="clique_remover", type="tertiary",
                ),
            },
        )

    acao = st.session_state["acao_linha"]
    if acao is not None:
        tipo_acao, id_selecionado = acao
        if id_selecionado not in df["id"].values:
            st.session_state["acao_linha"] = None
        elif tipo_acao == "editar":
            registro = df.loc[df["id"] == id_selecionado].iloc[0]
            st.divider()
            st.subheader("Editar registro")
            with st.form("form_edicao"):
                valores = campos_formulario(f"edit_{id_selecionado}", atual=registro)
                col_salvar, col_cancelar = st.columns(2)
                salvar = col_salvar.form_submit_button("Salvar alterações")
                cancelar = col_cancelar.form_submit_button("Cancelar edição")

            if salvar:
                df.loc[df["id"] == id_selecionado, list(valores.keys())] = list(valores.values())
                salvar_dados(df)
                st.session_state["acao_linha"] = None
                st.success("Registro atualizado com sucesso.")
                st.rerun()
            if cancelar:
                st.session_state["acao_linha"] = None
                st.rerun()
        elif tipo_acao == "remover":
            registro = df.loc[df["id"] == id_selecionado].iloc[0]
            st.divider()
            st.warning(
                f"Tem certeza que deseja excluir o registro de idade {int(registro['age'])}, "
                f"região {registro['region']}? Essa ação não pode ser desfeita."
            )
            col_sim, col_nao = st.columns(2)
            if col_sim.button("Sim, excluir"):
                df = df[df["id"] != id_selecionado]
                salvar_dados(df)
                st.session_state["acao_linha"] = None
                st.success("Registro excluído com sucesso.")
                st.rerun()
            if col_nao.button("Cancelar"):
                st.session_state["acao_linha"] = None
                st.rerun()


elif pagina == "Cadastro":
    st.title("Cadastro de novo registro")

    with st.form("form_cadastro", clear_on_submit=True):
        valores = campos_formulario("cadastro")
        cadastrar = st.form_submit_button("Cadastrar")

    if cadastrar:
        novo_registro = pd.DataFrame([{**valores, "id": str(uuid.uuid4())}])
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
