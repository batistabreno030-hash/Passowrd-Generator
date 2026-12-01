
import secrets
import string
import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
from datetime import datetime

ARQUIVO = "senhas.json"

def carregar_dados():
    if os.path.exists(ARQUIVO):
        try:
            with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                dados.setdefault("historico", [])
                dados.setdefault("salvas", [])
                return dados
        except (json.JSONDecodeError, OSError):
            messagebox.showerror(
                "Erro",
                "Não foi possível carregar o arquivo de senhas."
            )

    return {
        "historico": [],
        "salvas": []
    }

def salvar_dados():
    with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)


dados = carregar_dados()

def gerar_senha():
    try:
        tamanho = int(spin_tamanho.get())
    except ValueError:
        messagebox.showerror(
            "Erro",
            "Insira um número válido para o tamanho."
        )
        return

    if tamanho < 4 or tamanho > 64:
        messagebox.showerror(
            "Erro",
            "O tamanho deve estar entre 4 e 64 caracteres."
        )
        return

    caracteres = ""

    if var_maiusculas.get():
        caracteres += string.ascii_uppercase

    if var_minusculas.get():
        caracteres += string.ascii_lowercase

    if var_numeros.get():
        caracteres += string.digits

    if var_simbolos.get():
        caracteres += string.punctuation

    if not caracteres:
        messagebox.showwarning(
            "Aviso",
            "Selecione pelo menos um tipo de caractere!"
        )
        return

    senha = "".join(
        secrets.choice(caracteres) for _ in range(tamanho)
    )

    entry_senha.delete(0, tk.END)
    entry_senha.insert(0, senha)

    registro = {
        "senha": senha,
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    }

    dados["historico"].insert(0, registro)

    dados["historico"] = dados["historico"][:50]

    salvar_dados()

def copiar_senha():
    senha = entry_senha.get()

    if senha:
        root.clipboard_clear()
        root.clipboard_append(senha)
        root.update()

        messagebox.showinfo(
            "Sucesso",
            "Senha copiada para a área de transferência!"
        )
    else:
        messagebox.showwarning(
            "Aviso",
            "Gere uma senha primeiro!"
        )


def guardar_senha():
    senha = entry_senha.get()

    if not senha:
        messagebox.showwarning(
            "Aviso",
            "Gere uma senha antes de salvá-la!"
        )
        return

    nome = simpledialog.askstring(
        "Salvar senha",
        "Digite o nome da conta ou serviço:",
        parent=root
    )

    if nome is None:
        return

    nome = nome.strip()

    if not nome:
        messagebox.showwarning(
            "Aviso",
            "Digite um nome para identificar a senha."
        )
        return

    registro = {
        "nome": nome,
        "senha": senha,
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    }

    dados["salvas"].insert(0, registro)

    salvar_dados()

    messagebox.showinfo(
        "Sucesso",
        f"Senha de {nome} salva com sucesso!"
    )

def abrir_historico():
    janela = tk.Toplevel(root)
    janela.title("Histórico de Senhas")
    janela.geometry("450x380")
    janela.resizable(False, False)

    tk.Label(
        janela,
        text="Histórico de Senhas",
        font=("Arial", 15, "bold")
    ).pack(pady=10)

    lista = tk.Listbox(
        janela,
        width=55,
        height=12
    )
    lista.pack(padx=10, pady=10)

    def atualizar_lista():
        lista.delete(0, tk.END)

        for i, item in enumerate(dados["historico"]):
            lista.insert(
                tk.END,
                f"{i + 1}. {item['data']} - {len(item['senha'])} caracteres"
            )

    def obter_selecao():
        selecao = lista.curselection()

        if not selecao:
            messagebox.showwarning(
                "Aviso",
                "Selecione uma senha!",
                parent=janela
            )
            return None

        return selecao[0]

    def ver_senha():
        indice = obter_selecao()

        if indice is not None:
            senha = dados["historico"][indice]["senha"]

            messagebox.showinfo(
                "Senha",
                senha,
                parent=janela
            )

    def copiar_historico():
        indice = obter_selecao()

        if indice is not None:
            senha = dados["historico"][indice]["senha"]

            root.clipboard_clear()
            root.clipboard_append(senha)
            root.update()

            messagebox.showinfo(
                "Sucesso",
                "Senha copiada!",
                parent=janela
            )

    def excluir_historico():
        indice = obter_selecao()

        if indice is not None:
            confirmar = messagebox.askyesno(
                "Confirmar",
                "Deseja excluir esta senha do histórico?",
                parent=janela
            )

            if confirmar:
                dados["historico"].pop(indice)
                salvar_dados()
                atualizar_lista()

    frame_botoes = tk.Frame(janela)
    frame_botoes.pack(pady=5)

    tk.Button(
        frame_botoes,
        text="Ver Senha",
        command=ver_senha
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Copiar",
        command=copiar_historico
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Excluir",
        command=excluir_historico
    ).pack(side=tk.LEFT, padx=5)

    atualizar_lista()

def abrir_senhas_salvas():
    janela = tk.Toplevel(root)
    janela.title("Senhas Salvas")
    janela.geometry("450x380")
    janela.resizable(False, False)

    tk.Label(
        janela,
        text="Minhas Senhas Salvas",
        font=("Arial", 15, "bold")
    ).pack(pady=10)

    lista = tk.Listbox(
        janela,
        width=55,
        height=12
    )
    lista.pack(padx=10, pady=10)

    def atualizar_lista():
        lista.delete(0, tk.END)

        for i, item in enumerate(dados["salvas"]):
            lista.insert(
                tk.END,
                f"{i + 1}. {item['nome']} - {item['data']}"
            )

    def obter_selecao():
        selecao = lista.curselection()

        if not selecao:
            messagebox.showwarning(
                "Aviso",
                "Selecione uma senha!",
                parent=janela
            )
            return None

        return selecao[0]

    def ver_senha():
        indice = obter_selecao()

        if indice is not None:
            item = dados["salvas"][indice]

            messagebox.showinfo(
                item["nome"],
                f"Senha: {item['senha']}",
                parent=janela
            )

    def copiar_salva():
        indice = obter_selecao()

        if indice is not None:
            senha = dados["salvas"][indice]["senha"]

            root.clipboard_clear()
            root.clipboard_append(senha)
            root.update()

            messagebox.showinfo(
                "Sucesso",
                "Senha copiada!",
                parent=janela
            )

    def excluir_salva():
        indice = obter_selecao()

        if indice is not None:
            confirmar = messagebox.askyesno(
                "Confirmar",
                "Deseja excluir esta senha salva?",
                parent=janela
            )

            if confirmar:
                dados["salvas"].pop(indice)
                salvar_dados()
                atualizar_lista()

    frame_botoes = tk.Frame(janela)
    frame_botoes.pack(pady=5)

    tk.Button(
        frame_botoes,
        text="Ver Senha",
        command=ver_senha
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Copiar",
        command=copiar_salva
    ).pack(side=tk.LEFT, padx=5)

    tk.Button(
        frame_botoes,
        text="Excluir",
        command=excluir_salva
    ).pack(side=tk.LEFT, padx=5)

    atualizar_lista()

root = tk.Tk()
root.title("Gerador de Senhas Aleatórias")
root.geometry("400x480")
root.resizable(False, False)

label_titulo = tk.Label(
    root,
    text="Gerador de Senhas",
    font=("Arial", 16, "bold")
)
label_titulo.pack(pady=10)


frame_tamanho = tk.Frame(root)
frame_tamanho.pack(pady=5)

label_tamanho = tk.Label(
    frame_tamanho,
    text="Tamanho da senha:",
    font=("Arial", 10)
)
label_tamanho.pack(side=tk.LEFT, padx=5)

spin_tamanho = tk.Spinbox(
    frame_tamanho,
    from_=4,
    to=64,
    width=5,
    font=("Arial", 10)
)
spin_tamanho.delete(0, tk.END)
spin_tamanho.insert(0, 12)
spin_tamanho.pack(side=tk.LEFT, padx=5)

var_maiusculas = tk.BooleanVar(value=True)
var_minusculas = tk.BooleanVar(value=True)
var_numeros = tk.BooleanVar(value=True)
var_simbolos = tk.BooleanVar(value=True)

frame_opcoes = tk.LabelFrame(
    root,
    text=" Opções de Caracteres ",
    font=("Arial", 10, "bold")
)
frame_opcoes.pack(pady=10, padx=20, fill="both")

tk.Checkbutton(
    frame_opcoes,
    text="Incluir Letras Maiúsculas (A-Z)",
    variable=var_maiusculas
).pack(anchor="w", padx=10, pady=2)

tk.Checkbutton(
    frame_opcoes,
    text="Incluir Letras Minúsculas (a-z)",
    variable=var_minusculas
).pack(anchor="w", padx=10, pady=2)

tk.Checkbutton(
    frame_opcoes,
    text="Incluir Números (0-9)",
    variable=var_numeros
).pack(anchor="w", padx=10, pady=2)

tk.Checkbutton(
    frame_opcoes,
    text="Incluir Símbolos (!@#$...)",
    variable=var_simbolos
).pack(anchor="w", padx=10, pady=2)

btn_gerar = tk.Button(
    root,
    text="Gerar Senha",
    command=gerar_senha,
    bg="#B31111",
    fg="white",
    font=("Arial", 10, "bold")
)
btn_gerar.pack(pady=5, fill="x", padx=40)

frame_saida = tk.Frame(root)
frame_saida.pack(pady=10)

entry_senha = tk.Entry(
    frame_saida,
    width=22,
    font=("Arial", 12),
    justify="center"
)
entry_senha.pack(side=tk.LEFT, padx=5)

btn_copiar = tk.Button(
    frame_saida,
    text="Copiar",
    command=copiar_senha,
    font=("Arial", 10)
)
btn_copiar.pack(side=tk.LEFT)

btn_salvar = tk.Button(
    root,
    text="Salvar Senha",
    command=guardar_senha,
    bg="#B31111",
    fg="white",
    font=("Arial", 10, "bold")
)
btn_salvar.pack(pady=5, fill="x", padx=40)

frame_gerenciamento = tk.Frame(root)
frame_gerenciamento.pack(pady=10)

tk.Button(
    frame_gerenciamento,
    text="Histórico",
    command=abrir_historico,
    width=15
).pack(side=tk.LEFT, padx=5)

tk.Button(
    frame_gerenciamento,
    text="Senhas Salvas",
    command=abrir_senhas_salvas,
    width=15
).pack(side=tk.LEFT, padx=5)

root.mainloop()
