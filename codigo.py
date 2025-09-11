import streamlit as st
import os
from datetime import datetime

class Produto:
    def __init__(self, nome, preco, quantidade):
        self.nome = nome
        self.preco = preco
        self.quantidade = quantidade

    def __str__(self):
        return f"{self.nome} | Preço: R${self.preco:.2f} | Estoque: {self.quantidade}"

class Venda:
    def __init__(self, produto, quantidade):
        self.data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.produto = produto.nome
        self.quantidade = quantidade
        self.valor_total = produto.preco * quantidade

    def __str__(self):
        return f"{self.data} | Produto: {self.produto} | Quantidade: {self.quantidade} | Total: R${self.valor_total:.2f}"

def carregar_produtos():
    produtos = []
    if os.path.exists("produtos.txt"):
        with open("produtos.txt", "r", encoding="utf-8") as f:
            for linha in f:
                try:
                    nome, preco, qtd = linha.strip().split(";")
                    produtos.append(Produto(nome, float(preco), int(qtd)))
                except ValueError:
                    pass
    return produtos

def salvar_produtos(produtos):
    with open("produtos.txt", "w", encoding="utf-8") as f:
        for p in produtos:
            f.write(f"{p.nome};{p.preco};{p.quantidade}\n")

def carregar_vendas():
    vendas = []
    if os.path.exists("vendas.txt"):
        with open("vendas.txt", "r", encoding="utf-8") as f:
            for linha in f:
                try:
                    data, produto, qtd, total = linha.strip().split(";")
                    venda = Venda(Produto(produto, float(total)/int(qtd), int(qtd)), int(qtd))
                    venda.data = data
                    venda.valor_total = float(total)
                    vendas.append(venda)
                except ValueError:
                    pass
    return vendas

def salvar_vendas(vendas):
    with open("vendas.txt", "w", encoding="utf-8") as f:
        for v in vendas:
            f.write(f"{v.data};{v.produto};{v.quantidade};{v.valor_total}\n")

def buscar_produto(produtos, nome_produto):
    for p in produtos:
        if p.nome.lower() == nome_produto.lower():
            return p
    return None

def cadastrar_produto(produtos, nome, preco, quantidade):
    p = buscar_produto(produtos, nome)
    if p:
        p.preco = preco
        p.quantidade += quantidade
    else:
        produtos.append(Produto(nome, preco, quantidade))
    salvar_produtos(produtos)

def listar_produtos(produtos):
    return [str(p) for p in produtos]

def registrar_venda(produtos, vendas, nome_produto, quantidade):
    p = buscar_produto(produtos, nome_produto)
    if not p:
        return False, "Erro: Produto não encontrado."
    if quantidade <= 0:
        return False, "Erro: Quantidade inválida."
    if p.quantidade < quantidade:
        return False, "Erro: Estoque insuficiente."
    p.quantidade -= quantidade
    venda = Venda(p, quantidade)
    vendas.append(venda)
    salvar_produtos(produtos)
    salvar_vendas(vendas)
    return True, f"Venda registrada: {venda}"

def listar_vendas(vendas):
    return [str(v) for v in vendas]

st.title("📦 Controle de Estoque e Vendas")

produtos = carregar_produtos()
vendas = carregar_vendas()

aba = st.sidebar.radio("Menu", ["Cadastrar Produto", "Listar Produtos", "Registrar Venda", "Listar Vendas"])

if aba == "Cadastrar Produto":
    st.header("Cadastrar Produto")
    nome = st.text_input("Nome do produto")
    preco = st.number_input("Preço", min_value=0.0, format="%.2f")
    quantidade = st.number_input("Quantidade", min_value=0, step=1)

    if st.button("Salvar Produto"):
        if nome.strip() == "":
            st.error("Nome do produto não pode estar vazio.")
        else:
            cadastrar_produto(produtos, nome, preco, int(quantidade))
            st.success("Produto cadastrado/atualizado com sucesso!")

elif aba == "Listar Produtos":
    st.header("Lista de Produtos")
    if produtos:
        for p in listar_produtos(produtos):
            st.write(p)
    else:
        st.info("Nenhum produto cadastrado.")

elif aba == "Registrar Venda":
    st.header("Registrar Venda")
    nomes_produtos = [p.nome for p in produtos]
    if nomes_produtos:
        nome_selecionado = st.selectbox("Produto", nomes_produtos)
        quantidade = st.number_input("Quantidade", min_value=1, step=1)

        if st.button("Registrar Venda"):
            sucesso, msg = registrar_venda(produtos, vendas, nome_selecionado, int(quantidade))
            if sucesso:
                st.success(msg)
            else:
                st.error(msg)
    else:
        st.warning("Cadastre produtos antes de registrar vendas.")

elif aba == "Listar Vendas":
    st.header("Histórico de Vendas")
    if vendas:
        for v in listar_vendas(vendas):
            st.write(v)
    else:
        st.info("Nenhuma venda registrada.")
