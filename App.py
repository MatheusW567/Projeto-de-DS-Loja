import streamlit as st
from codigo import (
    carregar_produtos, carregar_vendas,
    cadastrar_produto, listar_produtos,
    registrar_venda, listar_vendas
)

st.set_page_config(page_title="Sistema de Vendas", page_icon="🛒")

st.title("🛒 Sistema de Controle de Estoque e Vendas")

produtos = carregar_produtos()
vendas = carregar_vendas()

menu = st.sidebar.radio("Menu", ["Cadastrar Produto", "Listar Produtos", "Registrar Venda", "Listar Vendas"])

if menu == "Cadastrar Produto":
    st.header("Cadastrar Produto")
    nome = st.text_input("Nome do produto")
    preco = st.number_input("Preço", min_value=0.0, format="%.2f")
    quantidade = st.number_input("Quantidade", min_value=0, step=1)

    if st.button("Salvar"):
        if nome and preco > 0 and quantidade > 0:
            cadastrar_produto(produtos, nome, preco, quantidade)
            st.success(f"Produto '{nome}' cadastrado/atualizado com sucesso!")
        else:
            st.error("Preencha todos os campos corretamente.")

elif menu == "Listar Produtos":
    st.header("Lista de Produtos")
    lista = listar_produtos(produtos)
    if lista:
        for p in lista:
            st.write(p)
    else:
        st.info("Nenhum produto cadastrado.")

elif menu == "Registrar Venda":
    st.header("Registrar Venda")
    nomes_produtos = [p.nome for p in produtos]
    if nomes_produtos:
        produto_escolhido = st.selectbox("Produto", nomes_produtos)
        qtd = st.number_input("Quantidade", min_value=1, step=1)
        if st.button("Vender"):
            sucesso, msg = registrar_venda(produtos, vendas, produto_escolhido, qtd)
            if sucesso:
                st.success(msg)
            else:
                st.error(msg)
    else:
        st.warning("Não há produtos cadastrados para vender.")

elif menu == "Listar Vendas":
    st.header("Histórico de Vendas")
    lista = listar_vendas(vendas)
    if lista:
        for v in lista:
            st.write(v)
    else:
        st.info("Nenhuma venda registrada ainda.")
