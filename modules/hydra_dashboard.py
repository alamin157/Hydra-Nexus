import re
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime


def open_hydra_dashboard(parent, output_callback=None):
    win = tk.Toplevel(parent)
    win.title("HYDRA NEXUS - HYDRA CONTROL CENTER")
    win.geometry("1100x740")
    win.minsize(850, 580)

    path = shutil.which("hydra")
    services = []
    report_data = []

    header = tk.Frame(win, bg="#111827", height=65)
    header.pack(fill="x")

    tk.Label(
        header, text="HYDRA CONTROL CENTER",
        bg="#111827", fg="#38bdf8",
        font=("Arial", 18, "bold")
    ).pack(side="left", padx=18, pady=16)

    status = tk.StringVar(value="Initializing...")
    tk.Label(
        header, textvariable=status,
        bg="#111827", fg="#d1d5db"
    ).pack(side="right", padx=18)

    body = tk.Frame(win)
    body.pack(fill="both", expand=True, padx=12, pady=12)

    sidebar = tk.Frame(body, width=220)
    sidebar.pack(side="left", fill="y", padx=(0, 12))
    sidebar.pack_propagate(False)

    content = tk.Frame(body)
    content.pack(side="right", fill="both", expand=True)

    tk.Label(
        sidebar, text="CONTROL MENU",
        font=("Arial", 11, "bold")
    ).pack(anchor="w", pady=(0, 10))

    output = tk.Text(
        content, wrap="word",
        bg="#0b1220", fg="#d1fae5",
        insertbackground="white",
        font=("Courier New", 10)
    )
    scrollbar = ttk.Scrollbar(
        content, command=output.yview
    )
    output.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    output.pack(side="left", fill="both", expand=True)

    def show_output(title, text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("end", title + "\n")
        output.insert("end", "=" * 65 + "\n\n")
        output.insert("end", text or "(No output)")
        output.see("1.0")

    def add_report(title, text):
        report_data.append(
            f"\n\n{title}\n{'=' * 60}\n{text}"
        )

    def run_command(args, title, callback=None):
        if not path:
            show_output("HYDRA NOT FOUND", "Hydra executable not found.")
            return

        status.set("Loading...")

        def worker():
            try:
                result = subprocess.run(
                    [path] + args,
                    capture_output=True,
                    text=True,
                    timeout=25,
                    check=False
                )
                text = (
                    (result.stdout or "") +
                    "\n" +
                    (result.stderr or "")
                ).strip()

                def finish():
                    show_output(title, text)
                    add_report(title, text)
                    status.set("Ready")
                    if callback:
                        callback(text)

                win.after(0, finish)

            except Exception as exc:
                win.after(
                    0, lambda: show_output("ERROR", str(exc))
                )
                win.after(0, lambda: status.set("Error"))

        threading.Thread(target=worker, daemon=True).start()

    def category(service):
        s = service.lower()

        if any(x in s for x in (
            "http", "http-proxy"
        )):
            return "Web Services"

        if any(x in s for x in (
            "ssh", "ftp", "telnet", "rdp", "vnc",
            "rlogin", "rexec", "rsh", "smb",
            "pcanywhere", "radmin"
        )):
            return "Remote Access"

        if any(x in s for x in (
            "mysql", "postgres", "oracle", "mongodb",
            "redis", "mssql", "firebird", "memcached"
        )):
            return "Databases"

        if any(x in s for x in (
            "smtp", "imap", "pop3", "nntp"
        )):
            return "Mail Services"

        if any(x in s for x in (
            "ldap", "snmp", "socks", "sip", "xmpp",
            "asterisk", "cisco", "s7", "svn", "cvs"
        )):
            return "Network & Other"

        return "Other Services"

    def export_report():
        if not report_data:
            messagebox.showinfo(
                "No Report", "There is no collected report data yet."
            )
            return

        filename = filedialog.asksaveasfilename(
            parent=win,
            title="Export Hydra Report",
            defaultextension=".txt",
            filetypes=[("Text Report", "*.txt")]
        )

        if not filename:
            return

        content = (
            "HYDRA NEXUS - HYDRA CONTROL CENTER REPORT\n"
            f"Generated: {datetime.now().isoformat(timespec='seconds')}\n"
            f"Hydra path: {path or 'Not installed'}\n"
            + "".join(report_data)
        )

        try:
            with open(filename, "w", encoding="utf-8") as file:
                file.write(content)

            messagebox.showinfo(
                "Export Complete",
                "Report saved successfully:\n" + filename
            )
        except Exception as exc:
            messagebox.showerror("Export Error", str(exc))

    def open_module_screen(service):
        module = tk.Toplevel(win)
        module.title("HYDRA MODULE - " + service.upper())
        module.geometry("850x600")
        module.transient(win)

        top = tk.Frame(module, bg="#111827")
        top.pack(fill="x")

        tk.Label(
            top,
            text=service.upper() + " MODULE DOCUMENTATION",
            bg="#111827", fg="#38bdf8",
            font=("Arial", 15, "bold")
        ).pack(side="left", padx=15, pady=14)

        module_status = tk.StringVar(value="Ready")
        tk.Label(
            top, textvariable=module_status,
            bg="#111827", fg="white"
        ).pack(side="right", padx=15)

        info = tk.Text(
            module, wrap="word",
            bg="#0b1220", fg="#d1fae5",
            font=("Courier New", 10)
        )
        info.pack(fill="both", expand=True, padx=10, pady=10)

        def load():
            module_status.set("Loading official documentation...")

            def worker():
                try:
                    result = subprocess.run(
                        [path, "-U", service],
                        capture_output=True,
                        text=True,
                        timeout=20,
                        check=False
                    )
                    data = (
                        (result.stdout or "") +
                        "\n" +
                        (result.stderr or "")
                    ).strip()

                    def finish():
                        info.delete("1.0", "end")
                        info.insert(
                            "end",
                            "Official Hydra module usage documentation\n"
                            "Service: " + service + "\n"
                            + "=" * 55 + "\n\n"
                            + (data or "(No documentation returned)")
                        )
                        module_status.set("Loaded")
                        add_report(
                            "MODULE DOCUMENTATION: " + service,
                            data
                        )

                    module.after(0, finish)

                except Exception as exc:
                    module.after(
                        0,
                        lambda: module_status.set("Error: " + str(exc))
                    )

            threading.Thread(target=worker, daemon=True).start()

        buttons = tk.Frame(module)
        buttons.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(
            buttons, text="Reload Documentation",
            command=load
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons, text="Export Report",
            command=export_report
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons, text="Close",
            command=module.destroy
        ).pack(side="right", padx=4)

        load()

    def load_services():
        if not path:
            status.set("Hydra not installed")
            return

        status.set("Reading installed Hydra services...")

        def worker():
            try:
                result = subprocess.run(
                    [path, "-h"],
                    capture_output=True,
                    text=True,
                    timeout=20,
                    check=False
                )

                help_text = (
                    (result.stdout or "") +
                    "\n" +
                    (result.stderr or "")
                )

                match = re.search(
                    r"Supported services:\s*(.*?)(?:\n\s*\n|\Z)",
                    help_text,
                    re.IGNORECASE | re.DOTALL
                )

                found = []
                if match:
                    found = match.group(1).split()

                found = list(dict.fromkeys(found))

                def finish():
                    services.clear()
                    services.extend(found)

                    if found:
                        status.set(
                            f"Hydra ready - {len(found)} services"
                        )
                        build_service_buttons()
                        show_output(
                            "SUPPORTED HYDRA SERVICES",
                            "\n".join(found)
                        )
                        add_report(
                            "SUPPORTED SERVICES",
                            "\n".join(found)
                        )
                    else:
                        status.set("Could not parse service list")
                        show_output("OFFICIAL HELP", help_text)

                win.after(0, finish)

            except Exception as exc:
                win.after(
                    0, lambda: show_output("ERROR", str(exc))
                )
                win.after(0, lambda: status.set("Error"))

        threading.Thread(target=worker, daemon=True).start()

    tk.Label(
        sidebar, text="DOCUMENTATION",
        font=("Arial", 9, "bold")
    ).pack(anchor="w", pady=(5, 4))

    ttk.Button(
        sidebar, text="Official Hydra Help",
        command=lambda: run_command(
            ["-h"], "HYDRA OFFICIAL HELP"
        )
    ).pack(fill="x", pady=3)

    ttk.Button(
        sidebar, text="Hydra Version",
        command=lambda: run_command(
            ["-h"], "HYDRA VERSION AND HELP"
        )
    ).pack(fill="x", pady=3)

    ttk.Button(
        sidebar, text="Reload Services",
        command=load_services
    ).pack(fill="x", pady=3)

    ttk.Separator(sidebar).pack(fill="x", pady=12)

    tk.Label(
        sidebar, text="REPORTS",
        font=("Arial", 9, "bold")
    ).pack(anchor="w", pady=4)

    ttk.Button(
        sidebar, text="Export Report",
        command=export_report
    ).pack(fill="x", pady=3)

    ttk.Button(
        sidebar, text="Close Control Center",
        command=win.destroy
    ).pack(fill="x", pady=3)

    tk.Label(
        sidebar,
        text=(
            "\nModule screens display\n"
            "official usage documentation.\n\n"
            "No login attempts are launched\n"
            "from this dashboard."
        ),
        justify="left",
        fg="#64748b"
    ).pack(anchor="w", pady=12)

    tk.Label(
        content, text="SERVICE DIRECTORY",
        font=("Arial", 12, "bold")
    ).pack(anchor="w", pady=(0, 6))

    filters = tk.Frame(content)
    filters.pack(fill="x", pady=(0, 6))

    search_var = tk.StringVar()
    search_entry = ttk.Entry(
        filters, textvariable=search_var
    )
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

    category_var = tk.StringVar(value="All Categories")
    category_box = ttk.Combobox(
        filters,
        textvariable=category_var,
        state="readonly",
        values=[
            "All Categories",
            "Web Services",
            "Remote Access",
            "Databases",
            "Mail Services",
            "Network & Other",
            "Other Services"
        ]
    )
    category_box.pack(side="right")

    count_var = tk.StringVar(value="Loading services...")
    tk.Label(
        content, textvariable=count_var
    ).pack(anchor="w", pady=(0, 5))

    canvas = tk.Canvas(content, highlightthickness=0)
    scroll = ttk.Scrollbar(
        content, orient="vertical", command=canvas.yview
    )
    service_area = tk.Frame(canvas)

    service_area.bind(
        "<Configure>",
        lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

    canvas.create_window(
        (0, 0), window=service_area, anchor="nw"
    )
    canvas.configure(yscrollcommand=scroll.set)

    scroll.pack(side="right", fill="y")
    canvas.pack(fill="both", expand=True)

    def build_service_buttons(*_):
        for widget in service_area.winfo_children():
            widget.destroy()

        query = search_var.get().strip().lower()
        selected = category_var.get()

        filtered = [
            service for service in services
            if query in service.lower()
            and (
                selected == "All Categories"
                or category(service) == selected
            )
        ]

        count_var.set(
            f"Showing {len(filtered)} of {len(services)} services"
        )

        for index, service in enumerate(filtered):
            frame = ttk.Frame(service_area)
            frame.grid(
                row=index // 2,
                column=index % 2,
                sticky="ew",
                padx=4,
                pady=4
            )

            ttk.Button(
                frame,
                text=service + "  -  Open Module",
                command=lambda s=service: open_module_screen(s)
            ).pack(fill="x")

            ttk.Label(
                frame, text=category(service)
            ).pack(anchor="w", padx=5)

        service_area.columnconfigure(0, weight=1)
        service_area.columnconfigure(1, weight=1)

    search_var.trace_add(
        "write", build_service_buttons
    )
    category_box.bind(
        "<<ComboboxSelected>>", build_service_buttons
    )

    if path:
        status.set("Hydra detected: " + path)
        load_services()
    else:
        status.set("Hydra not installed")
        show_output(
            "INSTALLATION ERROR",
            "Hydra executable was not found."
        )
