import tkinter as tk
from tkinter import ttk
import subprocess
import shutil
import os
from datetime import datetime

APP = "HYDRA NEXUS"
BASE = os.path.expanduser("~/Hydra-Nexus")

BG = "#0B1220"
PANEL = "#111C2E"
ACCENT = "#00D5FF"
GREEN = "#35D07F"
WHITE = "#E8F0FA"
MUTED = "#91A4BD"

root = tk.Tk()
root.title(APP)
root.geometry("1050x680")
root.minsize(850, 550)
root.configure(bg=BG)

def log(message):
    os.makedirs(BASE + "/logs", exist_ok=True)
    with open(BASE + "/logs/activity.log", "a") as f:
        f.write(f"{datetime.now()} | {message}\n")

def show_output(title, command):
    output.delete("1.0", tk.END)
    output.insert(tk.END, f"HYDRA NEXUS / {title}\n")
    output.insert(tk.END, "=" * 55 + "\n\n")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20
        )
        output.insert(tk.END, result.stdout or "")
        output.insert(tk.END, result.stderr or "")
        log(title + " executed")
    except Exception as e:
        output.insert(tk.END, f"ERROR: {e}")

def tool_status():
    output.delete("1.0", tk.END)
    output.insert(tk.END, "SECURITY TOOL STATUS\n\n")

    tools = ["hydra", "john", "nmap", "sqlmap",
             "nikto", "gobuster", "msfconsole"]

    for tool in tools:
        path = shutil.which(tool)
        status = "INSTALLED" if path else "NOT FOUND"
        output.insert(tk.END, f"{tool:15} {status}\n")
        if path:
            output.insert(tk.END, f"                {path}\n")

    log("Tool status checked")

def hydra_help():
    show_output("HYDRA HELP", ["hydra", "-h"])

def john_help():
    show_output("JOHN HELP", ["john", "--help"])

def network_info():
    show_output("NETWORK INFORMATION", ["nmap", "--version"])

def show_services():
    show_output("HYDRA SERVICE INFORMATION", ["hydra", "-h"])

def clear_output():
    output.delete("1.0", tk.END)

# Header
header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=24, pady=18)

tk.Label(
    header, text="HYDRA NEXUS",
    font=("Arial", 25, "bold"),
    fg=ACCENT, bg=BG
).pack(side="left")

tk.Label(
    header, text="SECURITY DESKTOP SUITE  |  v1.0",
    font=("Arial", 9),
    fg=MUTED, bg=BG
).pack(side="right", pady=12)

# Status cards
cards = tk.Frame(root, bg=BG)
cards.pack(fill="x", padx=20)

for name, value in [
    ("HYDRA", "INSTALLED" if shutil.which("hydra") else "MISSING"),
    ("JOHN", "INSTALLED" if shutil.which("john") else "MISSING"),
    ("PYTHON GUI", "READY")
]:
    card = tk.Frame(cards, bg=PANEL, padx=18, pady=13)
    card.pack(side="left", fill="x", expand=True, padx=5)

    tk.Label(card, text=name, bg=PANEL,
             fg=MUTED, font=("Arial", 9)).pack(anchor="w")

    tk.Label(card, text=value, bg=PANEL,
             fg=GREEN, font=("Arial", 15, "bold")).pack(anchor="w")

# Main area
body = tk.Frame(root, bg=BG)
body.pack(fill="both", expand=True, padx=20, pady=18)

sidebar = tk.Frame(body, bg=PANEL, width=220)
sidebar.pack(side="left", fill="y", padx=(0, 12))
sidebar.pack_propagate(False)

tk.Label(
    sidebar, text="TOOL CENTER",
    bg=PANEL, fg=ACCENT,
    font=("Arial", 12, "bold")
).pack(pady=18)

def menu_button(label, command):
    tk.Button(
        sidebar, text=label,
        command=command,
        bg="#1B2A40", fg=WHITE,
        activebackground="#24415F",
        activeforeground=WHITE,
        relief="flat", anchor="w",
        padx=15, pady=11,
        font=("Arial", 10)
    ).pack(fill="x", padx=10, pady=4)

menu_button("Dashboard / Status", tool_status)
menu_button("Hydra Help", hydra_help)
menu_button("Hydra Services", show_services)
menu_button("John the Ripper", john_help)
menu_button("Network Information", network_info)
menu_button("Clear Output", clear_output)

# Output panel
content = tk.Frame(body, bg=PANEL)
content.pack(side="left", fill="both", expand=True)

tk.Label(
    content, text="CONTROL CONSOLE",
    bg=PANEL, fg=WHITE,
    font=("Arial", 14, "bold")
).pack(anchor="w", padx=16, pady=13)

output = tk.Text(
    content, bg="#080E18",
    fg="#B8F7D0",
    insertbackground=WHITE,
    font=("Courier", 10),
    relief="flat", wrap="word"
)
output.pack(fill="both", expand=True, padx=12, pady=(0, 12))

output.insert(
    tk.END,
    "Welcome to HYDRA NEXUS\n\n"
    "Select a module from the left menu.\n\n"
    "This application connects to your installed "
    "security tools.\n"
)

# Footer
footer = tk.Frame(root, bg=BG)
footer.pack(fill="x", padx=22, pady=(0, 12))

tk.Label(
    footer,
    text="AUTHORIZED SECURITY TESTING ONLY",
    bg=BG, fg=MUTED,
    font=("Arial", 8)
).pack(side="left")

tk.Label(
    footer, text="KALI NETHUNTER",
    bg=BG, fg=ACCENT,
    font=("Arial", 8, "bold")
).pack(side="right")

root.mainloop()
