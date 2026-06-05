import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# Configuração da página do Streamlit
st.set_page_config(page_title="DBK - Inteligência no PDV", layout="wide", page_icon="🧼")

# Dicionário de mapeamento de fotos simulando o banco de dados do Drive fornecido
# Na aplicação real, o Streamlit pode puxar direto os IDs ou links públicos dessas imagens
FOTOS_PRODUTOS = {
    "AMACIANTE": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "BATUTA": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "PINHO TROP": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "UAU ANTIBAC": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "LIMPEZA PERFUMADA": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "MULTIUSO": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "LAVA ROUPAS LÍQUIDO": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW",
    "CERAS PARA ASSOALHO": "https://lh3.googleusercontent.com/d/1XwRfC6bwvgFRHaDLPHRIxjsJJlW9WbDW"
}

# Função para carregar a base de dados com cache para performance
@st.cache_data
def carregar_dados():
    # Substitua pelo caminho correto do arquivo se necessário
    df = pd.read_excel("DBK IA.xlsx")
    df = df[df['Cliente - Código'] != '-']
    df['Data'] = pd.to_datetime(df['Data'])
    return df

try:
    df_vendas = carregar_dados()
    st.sidebar.success("Base de dados sincronizada com sucesso!")
except Exception as e:
    st.sidebar.error("Por favor, certifique-se de que o arquivo 'DBK IA.xlsx' está na mesma pasta deste script.")
    st.stop()

# --- BARRA LATERAL: ENTRADA DO VENDEDOR ---
st.sidebar.header("🔍 Identificação no PDV")
busca = st.sidebar.text_input("Digite o Código ou CNPJ do Cliente:")

if busca:
    # Filtrar cliente por código ou CNPJ
    df_cliente = df_vendas[
        (df_vendas['Cliente - Código'].astype(str) == busca)
        |
        (df_vendas['Cliente - CNPJ'].astype(str) == busca)
    ]

    if not df_cliente.empty:
        nome_cliente = df_cliente['Cliente - Nome'].iloc[0]
        ramo_cliente = df_cliente['Cliente - Ramo Receita'].iloc[0]
        cidade_cliente = df_cliente['Cliente - Cidade'].iloc[0]

        st.title(f"🏢 {nome_cliente}")
        st.markdown(
            f"**Segmento:** {ramo_cliente} | "
            f"**Cidade:** {cidade_cliente} | "
            f"**Frequência de Atendimento:** Quinzenal"
        )

        # Obter categorias que o cliente já compra e as que nunca comprou
        categorias_compradas = df_cliente['Material - Categoria'].unique()

        todas_categorias = [
            c for c in df_vendas['Material - Categoria'].unique()
            if c != '-'
        ]

        categorias_nao_positivadas = [
            c for c in todas_categorias
            if c not in categorias_compradas
        ]

        st.write("---")

        # --- ETAPA 1: INVENTÁRIO DO ESTOQUE NO PDV ---
        st.header("📋 Inventário Rápido de Estoque")

        st.write(
            "Insira o estoque atual encontrado na prateleira do cliente "
            "para as categorias recorrentes:"
        )

        col1, col2 = st.columns(2)

        estoque_atual_input = {}

        # Exibe campos de entrada dinâmicos com base no histórico do cliente
        for idx, cat in enumerate(categorias_compradas[:6]):
            with col1 if idx % 2 == 0 else col2:
                estoque_atual_input[cat] = st.number_input(
                    f"Estoque de {cat} (em caixas):",
                    min_value=0,
                    value=2,
                    step=1,
                    key=f"est_{cat}"
                )

        # --- ETAPA 2: PROCESSAMENTO E RELATÓRIO ---
        if st.button("🚀 Gerar Sugestão de Pedido com Fotos"):

            st.write("---")
            st.header("📦 Sugestão de Pedido Comercial Optimizada")

            itens_sugeridos = []

            # Lógica 1: Reposição baseada em giro e estoque informado
            for cat in categorias_compradas[:6]:

                giro_medio = (
                    df_cliente[
                        df_cliente['Material - Categoria'] == cat
                    ]['Qtde Sell Out']
                    .mean()
                )

                giro_quinzenal_sugerido = max(
                    1,
                    int(giro_medio * 2)
                )

                estoque_vendedor = estoque_atual_input[cat]

                if estoque_vendedor < giro_quinzenal_sugerido:

                    qtd_a_comprar = (
                        giro_quinzenal_sugerido -
                        estoque_vendedor
                    )

                    itens_sugeridos.append({
                        "Categoria": cat,
                        "Tipo": "🔄 Reposição de Estoque",
                        "Qtd Sugerida": f"{qtd_a_comprar} cx",
                        "Motivo": "Evitar ruptura com base no giro quinzenal.",
                        "Imagem": FOTOS_PRODUTOS.get(
                            cat,
                            "https://via.placeholder.com/150"
                        )
                    })

            # Lógica 2: Cruzamento de Positivação (Cross-selling)
            top_ramo = (
                df_vendas[
                    df_vendas['Cliente - Ramo Receita'] == ramo_cliente
                ]['Material - Categoria']
                .value_counts()
                .index
            )

            sugestoes_cross = [
                c for c in top_ramo
                if c in categorias_nao_positivadas
            ][:2]

            # CORREÇÃO AQUI
            for cat in sugestoes_cross:

                itens_sugeridos.append({
                    "Categoria": cat,
                    "Tipo": "🚀 Positivação (Mix Novo)",
                    "Qtd Sugerida": "1 cx (Teste)",
                    "Motivo": (
                        f"Item líder de vendas em outros "
                        f"{ramo_cliente}s da região."
                    ),
                    "Imagem": FOTOS_PRODUTOS.get(
                        cat,
                        "https://via.placeholder.com/150"
                    )
                })

            # Exibição Visual das sugestões com fotos
            if itens_sugeridos:

                for item in itens_sugeridos:

                    with st.container():

                        c_img, c_txt = st.columns([1, 3])

                        with c_img:
                            st.image(
                                item["Imagem"],
                                caption=item["Categoria"],
                                width=130
                            )

                        with c_txt:
                            st.subheader(
                                f"{item['Categoria']} ({item['Tipo']})"
                            )

                            st.markdown(
                                f"**Quantidade Recomendada:** "
                                f":green[{item['Qtd Sugerida']}]"
                            )

                            st.markdown(
                                f"*Motivação Comercial:* "
                                f"{item['Motivo']}"
                            )

                        st.write("---")

                # --- BOTÃO PARA EXPORTAR ---
                st.subheader("🖨️ Finalizar Atendimento")

                st.caption(
                    "O vendedor pode imprimir ou salvar em PDF "
                    "para apresentar direto ao comprador."
                )

                html_pedido = (
                    f"<h3>Pedido Sugerido - DBK</h3>"
                    f"<p><b>Cliente:</b> {nome_cliente}</p><hr>"
                )

                for item in itens_sugeridos:
                    html_pedido += (
                        f"<p><b>{item['Categoria']}</b> - "
                        f"{item['Qtd Sugerida']}<br>"
                        f"{item['Motivo']}</p>"
                    )

                st.download_button(
                    label="📥 Baixar Espelho do Pedido para o Cliente",
                    data=html_pedido,
                    file_name=f"pedido_{busca}.html",
                    mime="text/html"
                )

            else:
                st.info(
                    "O cliente está com o estoque perfeitamente "
                    "abastecido e o mix 100% positivado!"
                )

    else:
        st.error("Código ou CNPJ não localizado na base DBK IA.")

else:
    st.info(
        "👋 Olá! Insira o Código ou CNPJ do Cliente na barra lateral "
        "para iniciar o atendimento de campo."
    )