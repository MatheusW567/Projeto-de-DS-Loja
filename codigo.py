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


if __name__ == "__main__":
    produtos = carregar_produtos()
    vendas = carregar_vendas()

    while True:
        print("\n--- MENU ---")
        print("1. Cadastrar Produto")
        print("2. Listar Produtos")
        print("3. Registrar Venda")
        print("4. Listar Vendas")
        print("5. Sair")

        opcao = input("Escolha: ").strip()

        if opcao == "1":
            nome = input("Nome: ").strip()
            try:
                preco = float(input("Preço: ").strip())
                qtd = int(input("Quantidade: ").strip())
                if preco < 0 or qtd < 0:
                    print("Preço e quantidade devem ser positivos.")
                    continue
            except ValueError:
                print("Entrada inválida para preço ou quantidade.")
                continue
            cadastrar_produto(produtos, nome, preco, qtd)
            print("Produto cadastrado/atualizado com sucesso.")

        elif opcao == "2":
            if produtos:
                for p in listar_produtos(produtos):
                    print(p)
            else:
                print("Nenhum produto cadastrado.")

        elif opcao == "3":
            nome = input("Produto vendido: ").strip()
            try:
                qtd = int(input("Quantidade: ").strip())
            except ValueError:
                print("Quantidade inválida.")
                continue
            sucesso, msg = registrar_venda(produtos, vendas, nome, qtd)
            print(msg)

        elif opcao == "4":
            if vendas:
                for v in listar_vendas(vendas):
                    print(v)
            else:
                print("Nenhuma venda registrada.")

        elif opcao == "5":
            print("Saindo...")
            break

        else:
            print("Opção inválida. Tente novamente.")