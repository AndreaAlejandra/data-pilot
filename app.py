import os
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv
from requests import RequestException
from vendas import carregar, concluidos, METRICAS, formatar
from agente import responder

load_dotenv()
st.set_page_config(page_title="Data Pilot", layout="wide")
df = carregar()
with st.sidebar:
    st.title("◈ Data Pilot")
    pagina = st.radio("Navegação", ["Painel", "Conversa"], label_visibility="collapsed")
    st.divider()
    categoria = st.selectbox("Categoria", ["Todas"] + sorted(df.categoria.unique()))
    if categoria != "Todas":
        df = df[df.categoria == categoria]
    st.caption(f"{df.data.min():%d/%m/%Y} — {df.data.max():%d/%m/%Y}")
    st.caption("Data Pilot · Vendas de 2025")

if pagina == "Painel":
    st.title("Visão geral de vendas")
    st.caption("Vendas concluídas · A taxa de cancelamento considera todos os pedidos.")
    for i, (nome, (fn, titulo, desc)) in enumerate(METRICAS.items()):
        if i % 3 == 0:
            linha = st.columns(3)
        linha[i % 3].metric(titulo, formatar(nome, fn(df)), border=True, help=desc)
    vendas = concluidos(df)
    mensal = vendas.groupby(vendas.data.dt.strftime("%Y-%m")).receita.sum().reset_index()
    cidades = vendas.groupby("cidade").receita.sum().nlargest(5).sort_values().reset_index()
    esquerda, direita = st.columns([1.6, 1])
    for coluna, titulo, dados, x, y in [
        (esquerda, "Receita mensal", mensal, "data", "receita"),
        (direita, "Top 5 cidades", cidades, "receita", "cidade")]:
        with coluna.container(border=True):
            st.subheader(titulo)
            horizontal = x == "receita"
            fig = px.bar(dados, x=x, y=y, orientation="h" if horizontal else "v",
                         color_discrete_sequence=["#275689" if horizontal else "#008578"])
            fig.update_layout(height=290, margin=dict(t=10,b=10,l=5,r=5),
                              xaxis_title=None, yaxis_title=None, separators=",.")
            fig.update_traces(hovertemplate="%{y} · R$ %{x:,.2f}<extra></extra>" if horizontal
                              else "%{x} · R$ %{y:,.2f}<extra></extra>")
            if horizontal:
                fig.update_xaxes(tickprefix="R$ ")
            else:
                fig.update_xaxes(type="category", tickangle=-45)
                fig.update_yaxes(tickprefix="R$ ")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
else:
    st.title("Conversa com os dados")
    chave = os.getenv("OPENROUTER_API_KEY")
    st.caption(f"Categoria · {categoria}   |   " + ("OpenRouter" if chave else "Modo local · Palavras-chave, sem IA"))
    st.write("Pergunte sobre uma métrica por vez. Para mudar a categoria, use o filtro lateral.")
    st.caption("Receita total • Pedidos • Ticket médio • Clientes únicos • Receita por cliente • Cancelamento")
    historico = st.session_state.setdefault("chat_" + categoria, [])
    for papel, texto in historico:
        st.chat_message(papel).write(texto)
    if pergunta := st.chat_input("Qual a receita média por cliente?"):
        st.chat_message("user").write(pergunta)
        try:
            with st.spinner("Consultando vendas…"):
                resposta = responder(df, pergunta, chave)
        except (RequestException, ValueError, KeyError, IndexError, TypeError, AttributeError):
            resposta = "Falha no OpenRouter. Confira chave, limite e suporte a ferramentas e tente novamente."
        historico.extend([("user", pergunta), ("assistant", resposta)])
        st.chat_message("assistant").write(resposta)
