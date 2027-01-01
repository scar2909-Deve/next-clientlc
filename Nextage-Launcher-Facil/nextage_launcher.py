"""Nextage Launcher - criado por Scar2909. Requer conta Microsoft com Minecraft Java."""
import json, os, queue, subprocess, threading, webbrowser
import tkinter as tk
from tkinter import ttk, messagebox
from http.server import BaseHTTPRequestHandler, HTTPServer
import minecraft_launcher_lib as mll

VERSAO_MINIMA = "1.8.9"
REDIRECT = "http://localhost:8765/callback"
PASTA = os.path.join(os.path.dirname(mll.utils.get_minecraft_directory()), ".nextage")
ARQUIVO = os.path.join(PASTA, "launcher.json")
PADRAO = {"client_id": "", "refresh_token": "", "versao": "", "ram": 2, "fabric": False}

os.makedirs(PASTA, exist_ok=True)
try:
    with open(ARQUIVO, encoding="utf-8") as f:
        cfg = {**PADRAO, **json.load(f)}
except (OSError, ValueError):
    cfg = dict(PADRAO)


def salvar():
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(cfg, f)


def entrar_microsoft():
    """Devolve o perfil da conta. Reaproveita o login anterior se possível."""
    cid = cfg["client_id"]
    ms = mll.microsoft_account
    if cfg["refresh_token"]:
        try:
            return ms.complete_refresh(cid, None, REDIRECT, cfg["refresh_token"])
        except Exception:
            cfg["refresh_token"] = ""
    url, state, verifier = ms.get_secure_login_data(cid, REDIRECT)
    recebido = {}

    class Retorno(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/callback"):
                recebido["url"] = "http://localhost:8765" + self.path
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Pronto! Pode fechar esta página.".encode())

        def log_message(self, *a):
            pass

    with HTTPServer(("localhost", 8765), Retorno) as servidor:
        servidor.timeout = 300
        webbrowser.open(url)
        servidor.handle_request()
    if "url" not in recebido:
        raise RuntimeError("O login não foi concluído a tempo.")
    codigo = ms.parse_auth_code_url(recebido["url"], state)
    return ms.complete_login(cid, None, REDIRECT, codigo, verifier)


def jogar(versao, ram, fabric, avisar):
    avisar("Entrando na conta Microsoft...")
    conta = entrar_microsoft()
    cfg["refresh_token"] = conta["refresh_token"]
    salvar()
    progresso = {"setStatus": avisar}
    avisar(f"Baixando Minecraft {versao}...")
    mll.install.install_minecraft_version(versao, PASTA, callback=progresso)
    jogo = PASTA
    iniciar = versao
    if fabric:
        loader = mll.mod_loader.get_mod_loader("fabric")
        if not loader.is_minecraft_version_supported(versao):
            raise RuntimeError(f"O Fabric não existe para a versão {versao}. Desmarque a opção.")
        iniciar = loader.install(versao, PASTA, callback=progresso)
        jogo = os.path.join(PASTA, "perfis", versao)  # mods separados por versão
        os.makedirs(os.path.join(jogo, "mods"), exist_ok=True)
    opcoes = {"username": conta["name"], "uuid": conta["id"], "token": conta["access_token"],
              "jvmArguments": [f"-Xmx{ram}G"], "gameDirectory": jogo,
              "launcherName": "Nextage Launcher"}
    comando = mll.command.get_minecraft_command(iniciar, PASTA, opcoes)
    avisar("Abrindo o jogo...")
    subprocess.Popen(comando, cwd=jogo)
    avisar("Jogo iniciado.")


def lista_versoes():
    nomes = []
    for v in mll.utils.get_version_list():
        if v["type"] == "release":
            nomes.append(v["id"])
            if v["id"] == VERSAO_MINIMA:
                break
    return nomes


def main():
    janela = tk.Tk()
    janela.title("Nextage Launcher")
    janela.geometry("420x430")
    janela.resizable(False, False)
    janela.configure(bg="black")
    fila = queue.Queue()

    def rotulo(texto, **kw):
        w = tk.Label(janela, text=texto, bg="black", fg="white", **kw)
        w.pack(pady=(8, 2))
        return w

    rotulo("NEXTAGE LAUNCHER", font=("Segoe UI", 18, "bold"))
    rotulo("Criado por Scar2909")
    rotulo("Versão do Minecraft")
    versao = ttk.Combobox(janela, state="readonly", width=20)
    versao.pack()
    rotulo("Memória (GB)")
    ram = tk.IntVar(value=cfg["ram"])
    tk.Spinbox(janela, from_=1, to=16, textvariable=ram, width=5).pack()
    fabric = tk.BooleanVar(value=cfg["fabric"])
    tk.Checkbutton(janela, text="Usar Fabric (para mods)", variable=fabric, bg="black",
                   fg="white", selectcolor="black").pack(pady=6)
    rotulo("ID do aplicativo Microsoft (Azure)")
    cid = tk.Entry(janela, width=42)
    cid.insert(0, cfg["client_id"])
    cid.pack()
    estado = None

    def clicar():
        if not cid.get().strip() or not versao.get():
            messagebox.showwarning("Nextage", "Escolha a versão e preencha o ID do aplicativo.")
            return
        try:
            memoria = ram.get()
        except tk.TclError:
            messagebox.showwarning("Nextage", "A memória precisa ser um número.")
            return
        cfg.update(client_id=cid.get().strip(), versao=versao.get(), ram=memoria, fabric=fabric.get())
        salvar()
        botao.config(state="disabled")
        dados = (versao.get(), memoria, fabric.get())

        def trabalho():
            try:
                jogar(*dados, lambda t: fila.put(("estado", t)))
            except Exception as e:
                fila.put(("erro", str(e) or type(e).__name__))
            fila.put(("fim", None))

        threading.Thread(target=trabalho, daemon=True).start()

    def resetar():
        if messagebox.askyesno("Nextage", "Voltar tudo ao padrão e sair da conta?"):
            cfg.clear()
            cfg.update(PADRAO)
            salvar()
            ram.set(cfg["ram"])
            fabric.set(False)
            cid.delete(0, "end")
            if versao["values"]:
                versao.current(0)

    botao = tk.Button(janela, text="JOGAR", width=20, command=clicar)
    botao.pack(pady=10)
    tk.Button(janela, text="Resetar tudo ao padrão", command=resetar).pack()
    estado = rotulo("Carregando versões...", wraplength=390)

    def carregar():
        try:
            fila.put(("versoes", lista_versoes()))
        except Exception as e:
            fila.put(("erro", f"Não foi possível carregar as versões: {e}"))

    def atender():  # só a thread principal mexe na janela
        while not fila.empty():
            tipo, valor = fila.get()
            if tipo == "versoes":
                versao["values"] = valor
                versao.set(cfg["versao"] if cfg["versao"] in valor else valor[0])
                estado.config(text="Pronto.")
            elif tipo == "estado":
                estado.config(text=valor)
            elif tipo == "erro":
                estado.config(text="Erro.")
                messagebox.showerror("Nextage", valor)
            else:
                botao.config(state="normal")
        janela.after(100, atender)

    threading.Thread(target=carregar, daemon=True).start()
    atender()
    janela.mainloop()


if __name__ == "__main__":
    main()
