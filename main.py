import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import shutil
import os
import re
import threading
import queue
from datetime import datetime
from pathlib import Path

from core.tool_manager import ToolManager
from modules.system_audit import run_system_audit
from modules.hydra_dashboard import open_hydra_dashboard

APP = "HYDRA NEXUS"
BASE = Path(__file__).resolve().parent
LOGS = BASE / "logs"
REPORTS = BASE / "reports"
WORDLISTS = BASE / "wordlists"

for folder in (LOGS, REPORTS, WORDLISTS):
    folder.mkdir(exist_ok=True)

BG = "#0B1220"
PANEL = "#111C2E"
ACCENT = "#00D5FF"
GREEN = "#35D07F"
WHITE = "#E8F0FA"
MUTED = "#91A4BD"

root = tk.Tk()
root.title(APP)
root.geometry("1100x720")
root.minsize(900, 600)
root.configure(bg=BG)

events = queue.Queue()

def log(message):
    with open(LOGS / "activity.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} | {message}\n")

def write_output(title, text):
    output.delete("1.0", tk.END)
    output.insert(tk.END, f"HYDRA NEXUS / {title}\n")
    output.insert(tk.END, "=" * 65 + "\n\n")
    output.insert(tk.END, str(text))
    output.see(tk.END)

def background(title, function):
    status_var.set(f"Running: {title}")
    output.delete("1.0", tk.END)
    output.insert(tk.END, f"{title}\nPlease wait...\n")

    def worker():
        try:
            result = function()
            events.put((title, str(result), None))
        except Exception as exc:
            events.put((title, "", str(exc)))

    threading.Thread(target=worker, daemon=True).start()

def poll_events():
    try:
        while True:
            title, result, error = events.get_nowait()
            if error:
                write_output(title, "ERROR: " + error)
                status_var.set("Operation failed")
                log(title + " failed: " + error)
            else:
                write_output(title, result)
                status_var.set("Ready")
                log(title + " completed")
    except queue.Empty:
        pass
    root.after(150, poll_events)

def tool_status():
    def task():
        data = ToolManager.summary()
        lines = [
            f"Installed: {data['installed']} / {data['total']}",
            f"Missing: {data['missing']}", ""
        ]
        for item in data["tools"]:
            lines.append(f"{item['name']}: {item['status']}")
            if item["installed"]:
                lines.append("  Path: " + item["executable"])
                lines.append("  Info: " + item["version"])
            lines.append("")
        return "\n".join(lines)
    background("SECURITY TOOL INVENTORY", task)

def system_audit():
    def task():
        report = run_system_audit()
        return (
            f"Platform: {report['platform']}\n"
            f"System: {report['system']}\n"
            f"Machine: {report['machine']}\n"
            f"Python: {report['python']}\n"
            f"Installed security tools: "
            f"{report['tool_inventory']['installed']}/"
            f"{report['tool_inventory']['total']}\n\n"
            "Read-only system audit."
        )
    background("SYSTEM AUDIT", task)

def show_help(tool, args):
    path = shutil.which(tool)
    if not path:
        write_output(tool.upper(), f"{tool} is not installed.")
        return
    background(tool.upper() + " HELP", lambda: subprocess.run(
        [path, *args], capture_output=True, text=True, timeout=20
    ).stdout + subprocess.run(
        [path, *args], capture_output=True, text=True, timeout=20
    ).stderr)

def nmap_audit():
    target = target_entry.get().strip()
    if not target or not re.fullmatch(
        r"[A-Za-z0-9.-]+", target
    ) or ".." in target or target.startswith("-"):
        messagebox.showerror(
            "Invalid target",
            "Enter one valid IP address or hostname. CIDR ranges are not accepted."
        )
        return

    if not messagebox.askyesno(
        "Authorization required",
        f"Run a service audit against {target}?\n\n"
        "Continue only if you own this system or have explicit permission."
    ):
        return

    path = shutil.which("nmap")
    if not path:
        write_output("NMAP AUDIT", "Nmap is not installed.")
        return

    def task():
        result = subprocess.run(
            [path, "-sV", "--top-ports", "100", "-T3", target],
            capture_output=True, text=True, timeout=180
        )
        text = result.stdout + "\n" + result.stderr
        if result.returncode not in (0, 1):
            raise RuntimeError(text or f"Nmap exit code: {result.returncode}")
        return text
    background("NMAP SERVICE AUDIT: " + target, task)

def create_wordlist():
    win = tk.Toplevel(root)
    win.title("Create Wordlist")
    win.geometry("550x430")
    win.configure(bg=BG)

    tk.Label(
        win, text="ONE ENTRY PER LINE",
        bg=BG, fg=ACCENT, font=("Arial", 12, "bold")
    ).pack(pady=12)

    box = tk.Text(
        win, bg="#080E18", fg=WHITE,
        insertbackground=WHITE, font=("Courier", 11)
    )
    box.pack(fill="both", expand=True, padx=12, pady=8)

    def save():
        from tkinter import simpledialog
        name = simpledialog.askstring(
            "Save wordlist", "Filename (without path):", parent=win
        )
        if not name:
            return
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,60}", name):
            messagebox.showerror("Invalid name", "Use letters, numbers, . _ or - only.")
            return
        if not name.endswith(".txt"):
            name += ".txt"
        destination = WORDLISTS / name
        if destination.exists() and not messagebox.askyesno(
            "Overwrite?", f"{name} already exists. Replace it?"
        ):
            return
        destination.write_text(box.get("1.0", "end-1c"), encoding="utf-8")
        log("Wordlist created: " + name)
        messagebox.showinfo("Saved", str(destination))
        win.destroy()

    tk.Button(
        win, text="SAVE WORDLIST", command=save,
        bg=ACCENT, fg="#07111E", relief="flat",
        padx=20, pady=9
    ).pack(pady=10)

def open_wordlist():
    path = filedialog.askopenfilename(
        initialdir=WORDLISTS,
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    if not path:
        return
    try:
        content = Path(path).read_text(encoding="utf-8", errors="replace")
        write_output("WORDLIST: " + Path(path).name, content)
        log("Wordlist opened: " + path)
    except OSError as exc:
        messagebox.showerror("Open failed", str(exc))

def export_report():
    content = output.get("1.0", "end-1c")
    if not content.strip():
        messagebox.showwarning("Empty", "There is no output to export.")
        return
    name = "HYDRA-NEXUS-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".txt"
    path = filedialog.asksaveasfilename(
        initialdir=REPORTS, initialfile=name,
        defaultextension=".txt",
        filetypes=[("Text report", "*.txt")]
    )
    if not path:
        return
    Path(path).write_text(content, encoding="utf-8")
    log("Report exported: " + path)
    status_var.set("Report saved")
    messagebox.showinfo("Report saved", path)

def show_logs():
    path = LOGS / "activity.log"
    content = path.read_text(encoding="utf-8") if path.exists() else "No activity yet."
    write_output("ACTIVITY LOG", content)

def clear_output():
    output.delete("1.0", tk.END)
    status_var.set("Ready")

# Header
header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=22, pady=15)

tk.Label(
    header, text="HYDRA NEXUS",
    font=("Arial", 25, "bold"), fg=ACCENT, bg=BG
).pack(side="left")

tk.Label(
    header, text="SECURITY DESKTOP SUITE | v1.1",
    font=("Arial", 9), fg=MUTED, bg=BG
).pack(side="right", pady=12)

# Status cards
cards = tk.Frame(root, bg=BG)
cards.pack(fill="x", padx=18)

for name, value in [
    ("HYDRA", "READY" if shutil.which("hydra") else "MISSING"),
    ("NMAP", "READY" if shutil.which("nmap") else "MISSING"),
    ("PYTHON GUI", "READY")
]:
    card = tk.Frame(cards, bg=PANEL, padx=18, pady=11)
    card.pack(side="left", fill="x", expand=True, padx=5)
    tk.Label(card, text=name, bg=PANEL, fg=MUTED).pack(anchor="w")
    tk.Label(
        card, text=value, bg=PANEL, fg=GREEN,
        font=("Arial", 14, "bold")
    ).pack(anchor="w")

body = tk.Frame(root, bg=BG)
body.pack(fill="both", expand=True, padx=18, pady=15)

sidebar = tk.Frame(body, bg=PANEL, width=225)
sidebar.pack(side="left", fill="y", padx=(0, 12))
sidebar.pack_propagate(False)

tk.Label(
    sidebar, text="TOOL CENTER", bg=PANEL,
    fg=ACCENT, font=("Arial", 12, "bold")
).pack(pady=12)

def menu_button(label, command):
    tk.Button(
        sidebar, text=label, command=command,
        bg="#1B2A40", fg=WHITE,
        activebackground="#24415F", activeforeground=WHITE,
        relief="flat", anchor="w", padx=12, pady=8,
        font=("Arial", 9)
    ).pack(fill="x", padx=9, pady=3)

menu_button("Dashboard / Tool Status", tool_status)
menu_button("System Audit", system_audit)
menu_button("Nmap Service Audit", nmap_audit)
menu_button("HYDRA CONTROL CENTER", lambda: open_hydra_dashboard(root, write_output))
menu_button("John Help", lambda: show_help("john", ["--help"]))
menu_button("Create Wordlist", create_wordlist)
menu_button("Open Wordlist", open_wordlist)
menu_button("Export Report", export_report)
menu_button("Activity Log", show_logs)
menu_button("Clear Console", clear_output)

content = tk.Frame(body, bg=PANEL)
content.pack(side="left", fill="both", expand=True)

tk.Label(
    content, text="CONTROL CONSOLE",
    bg=PANEL, fg=WHITE, font=("Arial", 13, "bold")
).pack(anchor="w", padx=14, pady=(12, 5))

target_row = tk.Frame(content, bg=PANEL)
target_row.pack(fill="x", padx=12, pady=7)

tk.Label(
    target_row, text="Nmap target:", bg=PANEL, fg=MUTED
).pack(side="left")

target_entry = tk.Entry(
    target_row, bg="#080E18", fg=WHITE,
    insertbackground=WHITE, relief="flat"
)
target_entry.pack(side="left", fill="x", expand=True, padx=8, ipady=6)
target_entry.insert(0, "127.0.0.1")

output = tk.Text(
    content, bg="#080E18", fg="#B8F7D0",
    insertbackground=WHITE, font=("Courier", 10),
    relief="flat", wrap="word"
)
output.pack(fill="both", expand=True, padx=12, pady=10)

output.insert(
    tk.END,
    "Welcome to HYDRA NEXUS v1.1\n\n"
    "Select a module from the left menu.\n"
    "Nmap audit is limited to one explicitly entered host.\n"
    "Use only systems you own or are authorized to assess.\n"
)

footer = tk.Frame(root, bg=BG)
footer.pack(fill="x", padx=22, pady=(0, 10))

status_var = tk.StringVar(value="Ready")
tk.Label(
    footer, textvariable=status_var,
    bg=BG, fg=GREEN, font=("Arial", 9)
).pack(side="left")

tk.Label(
    footer, text="AUTHORIZED SECURITY TESTING ONLY",
    bg=BG, fg=MUTED, font=("Arial", 8)
).pack(side="right")

root.after(150, poll_events)
root.mainloop()
