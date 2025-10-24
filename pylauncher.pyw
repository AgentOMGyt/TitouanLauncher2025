import http.server
import socketserver
import webbrowser
import threading
import minecraft_launcher_lib
import subprocess
from urllib.parse import urlparse, parse_qs
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import requests
import io
import os
import json
import zipfile

# --- Config ---
PORT = 8080
CLIENT_ID = "0ec34075-8993-414d-b835-6be76303b1f3"
REDIRECT_PATH = "/callback"
REDIRECT_URL = f"http://localhost:{PORT}{REDIRECT_PATH}"
LOGIN_FILE = "login_data.json"
FABRIC_VERSION = "1.21.1"

# URLs directes des fichiers JAR sur Modrinth
MOD_AUTOMOBILITY_URL = "https://cdn.modrinth.com/data/rqIsPf9F/versions/vvzu2A6h/automobility-0.5.0.h%2B1.21.1-fabric.jar"
FABRIC_API_URL = "https://cdn.modrinth.com/data/P7dR8mSH/versions/9xIK4e8l/fabric-api-0.116.6%2B1.21.1.jar"

# --- Fonctions Utilitaires ---
def save_login_data(data):
    with open(LOGIN_FILE, "w") as f:
        json.dump(data, f)

def load_login_data():
    if os.path.exists(LOGIN_FILE):
        with open(LOGIN_FILE, "r") as f:
            return json.load(f)
    return None

def delete_login_data():
    if os.path.exists(LOGIN_FILE):
        os.remove(LOGIN_FILE)

def is_jar_valid(path):
    try:
        with zipfile.ZipFile(path, 'r') as zip_ref:
            return zip_ref.testzip() is None
    except zipfile.BadZipFile:
        return False

# --- Authentification Microsoft ---
def connect_account():
    auth_code_container = {"code": None}

    class OAuthHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            return
        def do_GET(self):
            if self.path.startswith(REDIRECT_PATH):
                query = urlparse(self.path).query
                params = parse_qs(query)
                if "code" in params:
                    auth_code_container["code"] = params["code"][0]
                    self.send_response(200)
                    self.send_header("Content-type", "text/html; charset=utf-8")
                    self.end_headers()
                    self.wfile.write("<html><body>Connexion réussie ! Vous pouvez fermer cette page.</body></html>".encode("utf-8"))

    def start_server():
        with socketserver.TCPServer(("", PORT), OAuthHandler) as httpd:
            httpd.handle_request()

    threading.Thread(target=start_server, daemon=True).start()

    login_url, state, code_verifier = minecraft_launcher_lib.microsoft_account.get_secure_login_data(
        CLIENT_ID, REDIRECT_URL
    )
    webbrowser.open(login_url)

    while not auth_code_container["code"]:
        root.update()

    login_data = minecraft_launcher_lib.microsoft_account.complete_login(
        CLIENT_ID, None, REDIRECT_URL, auth_code_container["code"], code_verifier
    )

    if login_data and "access_token" in login_data:
        save_login_data(login_data)
        update_ui_with_account(login_data)
    else:
        status_label.config(text="Erreur de connexion", fg="#ff5555")

def update_ui_with_account(login_data):
    username = login_data["name"]
    uuid = login_data["id"]

    name_label.config(text=username)
    status_label.config(text="Connecté", fg="#55ff55")
    play_button.config(state=tk.NORMAL)
    login_button.pack_forget()
    logout_button.pack(pady=10)

    try:
        url_skin = f"https://crafatar.com/renders/body/{uuid}?overlay"
        response = requests.get(url_skin)
        if response.status_code == 200:
            img_data = io.BytesIO(response.content)
            skin_img = Image.open(img_data).resize((120, 240))
            skin_photo = ImageTk.PhotoImage(skin_img)
            skin_label.config(image=skin_photo)
            skin_label.image = skin_photo
    except Exception as e:
        print("Erreur chargement skin :", e)

def logout_account():
    delete_login_data()
    name_label.config(text="Non connecté")
    skin_label.config(image="")
    status_label.config(text="Déconnecté", fg="#ff5555")
    play_button.config(state=tk.DISABLED)
    logout_button.pack_forget()
    login_button.pack(pady=10)

# --- Téléchargement des mods ---
def download_mod(url, save_path, description):
    if not os.path.exists(save_path) or not is_jar_valid(save_path):
        status_label.config(text=f"Téléchargement de {description}...", fg="#ffaa00")
        root.update()
        try:
            r = requests.get(url)
            r.raise_for_status()
            with open(save_path, "wb") as f:
                f.write(r.content)
            if not is_jar_valid(save_path):
                raise ValueError(f"{description} téléchargé mais fichier invalide")
            status_label.config(text=f"{description} installé ✔️", fg="#55ff55")
            root.update()
        except Exception as e:
            if os.path.exists(save_path):
                os.remove(save_path)
            status_label.config(text=f"Erreur téléchargement {description} : {e}", fg="#ff5555")
            raise e

# --- Lancement Minecraft Fabric avec mods ---
def launch_minecraft():
    login_data = load_login_data()
    if not login_data:
        status_label.config(text="Connectez-vous d'abord", fg="#ff5555")
        return

    username = login_data["name"]
    uuid = login_data["id"]
    minecraft_directory = minecraft_launcher_lib.utils.get_minecraft_directory()

    # Installer Fabric si nécessaire
    fabric_loader = minecraft_launcher_lib.fabric.get_latest_loader_version()
    fabric_version_id = f"fabric-loader-{fabric_loader}-{FABRIC_VERSION}"
    version_path = os.path.join(minecraft_directory, "versions", fabric_version_id)

    if not os.path.exists(version_path):
        status_label.config(text="Installation de Fabric...", fg="#ffaa00")
        root.update()
        minecraft_launcher_lib.fabric.install_fabric(FABRIC_VERSION, minecraft_directory)
        status_label.config(text="Fabric installé ✔️", fg="#55ff55")
        root.update()

    # Créer le dossier mods
    mods_dir = os.path.join(minecraft_directory, "mods")
    os.makedirs(mods_dir, exist_ok=True)

    # Télécharger Fabric API et Automobility
    download_mod(FABRIC_API_URL, os.path.join(mods_dir, "fabric-api-0.116.6+1.21.1.jar"), "Fabric API")
    download_mod(MOD_AUTOMOBILITY_URL, os.path.join(mods_dir, "automobility-0.5.0.h+1.21.1.jar"), "Automobility")

    # Préparer options
    options = {
        "username": username,
        "uuid": uuid,
        "token": login_data["access_token"]
    }

    status_label.config(text="Lancement de Minecraft Fabric...", fg="#00ffcc")
    root.update()

    try:
        minecraft_command = minecraft_launcher_lib.command.get_minecraft_command(
            fabric_version_id, minecraft_directory, options
        )
        subprocess.run(minecraft_command, cwd=minecraft_directory, creationflags=subprocess.CREATE_NO_WINDOW)
        status_label.config(text="Minecraft lancé ✔️", fg="#55ff55")
    except Exception as e:
        status_label.config(text=f"Erreur lancement : {e}", fg="#ff5555")
        print("Erreur :", e)

# --- Interface ---
root = tk.Tk()
root.title("Minecraft Fabric Launcher")
root.geometry("1920x720")
root.configure(bg="#1e1e1e")
root.resizable(False, False)

style = ttk.Style()
style.configure("TButton", font=("Segoe UI", 11), padding=6)

# En-tête
title_frame = tk.Frame(root, bg="#252525", height=60)
title_frame.pack(fill="x")
title_label = tk.Label(title_frame, text="Minecraft Fabric Launcher", fg="#ffffff", bg="#252525", font=("Segoe UI", 16, "bold"))
title_label.pack(pady=10)

# Zone profil
profile_frame = tk.Frame(root, bg="#1e1e1e")
profile_frame.pack(pady=15)

skin_label = tk.Label(profile_frame, bg="#1e1e1e")
skin_label.pack(pady=10)

name_label = tk.Label(profile_frame, text="Non connecté", font=("Segoe UI", 13), fg="#ffffff", bg="#1e1e1e")
name_label.pack(pady=5)

status_label = tk.Label(profile_frame, text="Déconnecté", fg="#ff5555", bg="#1e1e1e", font=("Segoe UI", 10))
status_label.pack()

# Boutons
button_frame = tk.Frame(root, bg="#1e1e1e")
button_frame.pack(pady=20)

login_button = tk.Button(button_frame, text="Connexion Microsoft", command=connect_account,
                         bg="#0078D7", fg="white", font=("Segoe UI", 11, "bold"), width=22, height=2, bd=0, relief="flat")
login_button.pack(pady=10)

logout_button = tk.Button(button_frame, text="Déconnexion", command=logout_account,
                          bg="#d9534f", fg="white", font=("Segoe UI", 10, "bold"), width=20, height=1, bd=0, relief="flat")

play_button = tk.Button(root, text="▶ Jouer (Fabric 1.21.1 + Automobility)", command=launch_minecraft,
                        bg="#4CAF50", fg="white", font=("Segoe UI", 14, "bold"), width=28, height=2, bd=0, relief="flat", state=tk.DISABLED)
play_button.pack(pady=25)

# Charger compte si déjà connecté
existing_data = load_login_data()
if existing_data:
    update_ui_with_account(existing_data)

root.mainloop()
