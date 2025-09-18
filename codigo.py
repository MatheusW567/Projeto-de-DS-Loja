import streamlit as st
import os
import requests
from datetime import datetime

class Produto:
    def __init__(self, nome, preco, quantidade):
        self.nome = nome
        self.preco = preco
        self.quantidade = quantidade

    def __str__(self):
        return f"{self.nome} | Preço: R${self.preco:.2f} | Estoque: {self.quantidade}"

class Cliente:
    def __init__(self, cpf, nome, data_nascimento, endereco, telefone):
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.endereco = endereco
        self.telefone = telefone

    def __str__(self):
        return f"{self.cpf} | {self.nome} | Nasc: {self.data_nascimento} | Endereço: {self.endereco} | Tel: {self.telefone}"

class Venda:
    def __init__(self, cliente_cpf, produto, quantidade):
        self.data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.cliente_cpf = cliente_cpf
        self.produto = produto.nome
        self.quantidade = quantidade
        self.valor_total = produto.preco * quantidade

    def __str__(self):
        return f"{self.data} | Cliente CPF: {self.cliente_cpf} | Produto: {self.produto} | Quantidade: {self.quantidade} | Total: R${self.valor_total:.2f}"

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
                    data, cliente_cpf, produto, qtd, total = linha.strip().split(";")
                    v = Venda(Cliente(cliente_cpf, "", "", "", ""), Produto(produto, float(total)/int(qtd), int(qtd)), int(qtd))
                    v.data = data
                    v.valor_total = float(total)
                    vendas.append(v)
                except ValueError:
                    pass
    return vendas

def salvar_vendas(vendas):
    with open("vendas.txt", "w", encoding="utf-8") as f:
        for v in vendas:
            f.write(f"{v.data};{v.cliente_cpf};{v.produto};{v.quantidade};{v.valor_total}\n")

def carregar_clientes():
    clientes = {}
    if os.path.exists("cliente.txt"):
        with open("cliente.txt", "r", encoding="utf-8") as f:
            for linha in f:
                try:
                    cpf, nome, data_nasc, endereco, telefone = linha.strip().split(";")
                    clientes[cpf] = Cliente(cpf, nome, data_nasc, endereco, telefone)
                except ValueError:
                    pass
    return clientes 

def salvar_cliente(cliente: Cliente):
    clientes = carregar_clientes()
    if cliente.cpf in clientes:
        clientes[cliente.cpf] = cliente
    else:
        clientes[cliente.cpf] = cliente
    with open("cliente.txt", "w", encoding="utf-8") as f:
        for c in clientes.values():
            f.write(f"{c.cpf};{c.nome};{c.data_nascimento};{c.endereco};{c.telefone}\n")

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

def registrar_venda(produtos, vendas, clientes, nome_produto, quantidade, cliente_cpf):
    if cliente_cpf not in clientes:
        return False, "Erro: Cliente não cadastrado."
    p = buscar_produto(produtos, nome_produto)
    if not p:
        return False, "Erro: Produto não encontrado."
    if quantidade <= 0:
        return False, "Erro: Quantidade inválida."
    if p.quantidade < quantidade:
        return False, "Erro: Estoque insuficiente."
    p.quantidade -= quantidade
    venda = Venda(cliente_cpf, p, quantidade)
    vendas.append(venda)
    salvar_produtos(produtos)
    salvar_vendas(vendas)
    return True, f"Venda registrada: {venda}"

def listar_produtos(produtos):
    return [str(p) for p in produtos]

def listar_vendas(vendas):
    return [str(v) for v in vendas]

def consultar_cep(cep):
    """
    Consulta CEP na Brasil API, retorna endereço formatado ou None se não encontrado
    """
    cep_limpo = "".join([c for c in cep if c.isdigit()])
    url = f"https://brasilapi.com.br/api/cep/v1/{cep_limpo}"
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            partes = []
            if data.get("street"):
                partes.append(data["street"])
            if data.get("neighborhood"):
                partes.append(data["neighborhood"])
            if data.get("city"):
                partes.append(data["city"])
            if data.get("state"):
                partes.append(data["state"])
            endereco_formatado = ", ".join(partes)
            return endereco_formatado
        else:
            return None
    except Exception as e:
        return None

st.title("Controle de Estoque, Vendas e Clientes")

produtos = carregar_produtos()
vendas = carregar_vendas()
clientes = carregar_clientes()

aba = st.sidebar.radio("Menu", ["Cadastrar Produto", "Listar Produtos", "Cadastrar Cliente", "Registrar Venda", "Listar Vendas", "Listar Clientes"])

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

elif aba == "Cadastrar Cliente":
    st.header("Cadastrar Cliente")
    cpf = st.text_input("CPF")
    nome_cl = st.text_input("Nome completo")
    data_nasc = st.date_input("Data de nascimento")
    cep = st.text_input("CEP (somente números)")
    telefone = st.text_input("Telefone")

    if st.button("Salvar Cliente"):
        if not (cpf.strip() and nome_cl.strip() and telefone.strip() and cep.strip()):
            st.error("Por favor, preencha todos os campos obrigatórios.")
        else:
            endereco = consultar_cep(cep)
            if endereco is None:
                st.error("CEP não encontrado ou erro na consulta. Verifique e tente novamente.")
            else:
                cliente = Cliente(cpf.strip(), nome_cl.strip(), data_nasc.strftime("%d/%m/%Y"), endereco, telefone.strip())
                salvar_cliente(cliente)
                st.success(f"Cliente salvo com sucesso! Endereço: {endereco}")

elif aba == "Registrar Venda":
    st.header("Registrar Venda")
    nomes_produtos = [p.nome for p in produtos]
    cpfs_clientes = list(clientes.keys())

    if not clientes:
        st.warning("Cadastre clientes antes de registrar vendas.")
    elif not produtos:
        st.warning("Cadastre produtos antes de registrar vendas.")
    else:
        cliente_cpf_sel = st.selectbox("Cliente (CPF)", cpfs_clientes)
        nome_selecionado = st.selectbox("Produto", nomes_produtos)
        quantidade = st.number_input("Quantidade", min_value=1, step=1)

        if st.button("Registrar Venda"):
            sucesso, msg = registrar_venda(produtos, vendas, clientes, nome_selecionado, int(quantidade), cliente_cpf_sel)
            if sucesso:
                st.success(msg)
            else:
                st.error(msg)

elif aba == "Listar Vendas":
    st.header("Histórico de Vendas")
    if vendas:
        for v in listar_vendas(vendas):
            st.write(v)
    else:
        st.info("Nenhuma venda registrada.")

elif aba == "Listar Clientes":
    st.header("Clientes Cadastrados")
    if clientes:
        for c in clientes.values():
            st.write(str(c))
    else:
        st.info("Nenhum cliente cadastrado.")
