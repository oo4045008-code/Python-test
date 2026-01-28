import mimetypes
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any
import tkinter as tk
from tkinter import ttk, filedialog, messagebox



# =========================
# 1) منطق البرنامج (قابل للاختبار)
# =========================

@dataclass
class FileReport:
    path: str
    filename: str
    size_bytes: int
    extension: str
    mime_type: str
    sha256: str
    is_text: bool
    preview: str
    checks: Dict[str, Any]


def _sha256_bytes(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()


def _guess_is_text(data: bytes) -> bool:
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def run_checks(data: bytes, extension: str, mime_type: str) -> Dict[str, Any]:
    results: Dict[str, Any] = {}

    results["non_empty"] = (len(data) > 0)
    results["size_under_5mb"] = (len(data) <= 5 * 1024 * 1024)

    allowed_ext = {".txt", ".md", ".csv", ".json", ".py"}
    results["extension_allowed"] = (extension in allowed_ext)

    results["mime_is_reasonable"] = (mime_type != "application/octet-stream" or extension != "")

    is_text = _guess_is_text(data)
    results["looks_like_text"] = is_text

    if is_text:
        text = data.decode("utf-8", errors="replace")
        results["contains_at_least_10_chars"] = (len(text.strip()) >= 10)
        results["contains_no_forbidden_word"] = ("forbidden" not in text.lower())
    else:
        results["contains_at_least_10_chars"] = False
        results["contains_no_forbidden_word"] = True

    return results


def analyze_file(path: str, max_preview_chars: int = 600) -> FileReport:
    p = Path(path)
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    data = p.read_bytes()
    ext = p.suffix.lower()
    mime, _ = mimetypes.guess_type(str(p))
    mime = mime or "application/octet-stream"

    is_text = _guess_is_text(data)
    if is_text:
        preview = data.decode("utf-8", errors="replace")[:max_preview_chars]
    else:
        preview = data[:64].hex(" ")

    checks = run_checks(data=data, extension=ext, mime_type=mime)

    return FileReport(
        path=str(p),
        filename=p.name,
        size_bytes=len(data),
        extension=ext,
        mime_type=mime,
        sha256=_sha256_bytes(data),
        is_text=is_text,
        preview=preview,
        checks=checks,
    )


# =========================
# 2) واجهة Desktop Dark Modern (Tkinter)
# =========================

def launch_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    root = tk.Tk()
    root.title("Dark File Tester")
    root.geometry("980x620")
    root.minsize(980, 620)

    # ---- Dark Modern Theme ----
    BG      = "#0b1220"   # خلفية داكنة
    PANEL   = "#0f1a2b"   # لوح جانبي
    CARD    = "#121f33"   # بطاقة محتوى
    BORDER  = "#1d2b44"   # حدود
    TEXT    = "#e6edf7"   # نص فاتح
    MUTED   = "#9fb0c7"   # نص ثانوي
    ACCENT  = "#4da3ff"   # لون Accent
    BTN_BG  = "#183152"   # خلفية زر
    BTN_HOV = "#21406a"   # Hover
    GOOD    = "#2dd4bf"
    BAD     = "#fb7185"
    WARN    = "#fbbf24"

    root.configure(bg=BG)

    selected_path = tk.StringVar(value="No file selected")
    last_report: FileReport | None = None

    # ---- Helpers ----
    def style_button(btn: tk.Button):
        btn.configure(
            bg=BTN_BG,
            fg=TEXT,
            activebackground=BTN_HOV,
            activeforeground=TEXT,
            relief="flat",
            padx=14,
            pady=9,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        def _on_enter(_): btn.configure(bg=BTN_HOV)
        def _on_leave(_): btn.configure(bg=BTN_BG)
        btn.bind("<Enter>", _on_enter)
        btn.bind("<Leave>", _on_leave)

    def set_status(msg: str, kind: str = "info"):
        if kind == "ok":
            status_lbl.configure(fg=GOOD)
        elif kind == "bad":
            status_lbl.configure(fg=BAD)
        elif kind == "warn":
            status_lbl.configure(fg=WARN)
        else:
            status_lbl.configure(fg=MUTED)
        status_var.set(msg)

    def clear_views():
        # Clear info
        info_box.config(state="normal")
        info_box.delete("1.0", "end")
        info_box.config(state="disabled")

        # Clear checks table
        for item in checks_tree.get_children():
            checks_tree.delete(item)

        # Clear preview
        preview_box.config(state="normal")
        preview_box.delete("1.0", "end")
        preview_box.config(state="disabled")

    def render_report(report: FileReport):
        nonlocal last_report
        last_report = report

        clear_views()

        # Info box
        info = (
            f"Path: {report.path}\n"
            f"Name: {report.filename}\n"
            f"Size: {report.size_bytes} bytes\n"
            f"Extension: {report.extension}\n"
            f"MIME: {report.mime_type}\n"
            f"SHA-256: {report.sha256}\n"
            f"Text file: {report.is_text}\n"
        )
        info_box.config(state="normal")
        info_box.insert("end", info)
        info_box.config(state="disabled")

        # Checks table
        for k, v in report.checks.items():
            status = "PASS" if v else "FAIL"
            checks_tree.insert("", "end", values=(status, k), tags=("pass" if v else "fail",))

        # Preview
        preview_box.config(state="normal")
        preview_box.insert("end", report.preview)
        preview_box.config(state="disabled")

        # Status summary
        fails = sum(1 for v in report.checks.values() if not v)
        if fails == 0:
            set_status("All checks passed.", "ok")
        else:
            set_status(f"{fails} check(s) failed.", "warn")

    def on_browse():
        file_path = filedialog.askopenfilename(title="Choose a file")
        if file_path:
            selected_path.set(file_path)
            set_status("File selected. Click Test.", "info")

    def on_test():
        path = selected_path.get()
        if not path or path == "No file selected":
            messagebox.showwarning("Missing file", "Select a file first.")
            return
        try:
            report = analyze_file(path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            set_status("Failed to analyze file.", "bad")
            return

        render_report(report)

    def on_copy_sha():
        if not last_report:
            messagebox.showinfo("Nothing to copy", "Run Test first.")
            return
        root.clipboard_clear()
        root.clipboard_append(last_report.sha256)
        set_status("SHA-256 copied to clipboard.", "ok")

    def on_copy_report():
        if not last_report:
            messagebox.showinfo("Nothing to copy", "Run Test first.")
            return

        lines = []
        lines.append("=== FILE INFO ===")
        lines.append(f"Path: {last_report.path}")
        lines.append(f"Name: {last_report.filename}")
        lines.append(f"Size: {last_report.size_bytes} bytes")
        lines.append(f"Extension: {last_report.extension}")
        lines.append(f"MIME: {last_report.mime_type}")
        lines.append(f"SHA-256: {last_report.sha256}")
        lines.append(f"Text file: {last_report.is_text}")
        lines.append("")
        lines.append("=== CHECKS ===")
        for k, v in last_report.checks.items():
            lines.append(f"{'PASS' if v else 'FAIL'}  {k}")
        lines.append("")
        lines.append("=== PREVIEW ===")
        lines.append(last_report.preview)

        text = "\n".join(lines)
        root.clipboard_clear()
        root.clipboard_append(text)
        set_status("Full report copied to clipboard.", "ok")

    # ---- Header ----
    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=18, pady=(16, 8))

    title = tk.Label(header, text="Dark File Tester", bg=BG, fg=TEXT, font=("Segoe UI", 18, "bold"))
    title.pack(side="left")

    tagline = tk.Label(
        header,
        text="Browse a file, run checks, and view preview locally.",
        bg=BG,
        fg=MUTED,
        font=("Segoe UI", 10),
    )
    tagline.pack(side="left", padx=14)

    # ---- Card container ----
    card = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    card.pack(fill="both", expand=True, padx=18, pady=(0, 18))

    # ---- Top controls ----
    controls = tk.Frame(card, bg=CARD)
    controls.pack(fill="x", padx=16, pady=14)

    path_lbl = tk.Label(
        controls,
        textvariable=selected_path,
        bg=CARD,
        fg=TEXT,
        font=("Segoe UI", 10),
        anchor="w",
        justify="left",
    )
    path_lbl.pack(fill="x", pady=(0, 10))

    btn_row = tk.Frame(controls, bg=CARD)
    btn_row.pack(fill="x")

    browse_btn = tk.Button(btn_row, text="Browse", command=on_browse)
    style_button(browse_btn)
    browse_btn.pack(side="left")

    test_btn = tk.Button(btn_row, text="Test", command=on_test)
    style_button(test_btn)
    test_btn.pack(side="left", padx=10)

    copy_sha_btn = tk.Button(btn_row, text="Copy SHA-256", command=on_copy_sha)
    style_button(copy_sha_btn)
    copy_sha_btn.pack(side="left")

    copy_report_btn = tk.Button(btn_row, text="Copy Report", command=on_copy_report)
    style_button(copy_report_btn)
    copy_report_btn.pack(side="left", padx=10)

    status_var = tk.StringVar(value="Select a file to begin.")
    status_lbl = tk.Label(controls, textvariable=status_var, bg=CARD, fg=MUTED, font=("Segoe UI", 10))
    status_lbl.pack(anchor="w", pady=(10, 0))

    # ---- Main split area ----
    main = tk.Frame(card, bg=CARD)
    main.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    main.grid_columnconfigure(0, weight=1, uniform="col")
    main.grid_columnconfigure(1, weight=1, uniform="col")
    main.grid_rowconfigure(0, weight=1)

    left = tk.Frame(main, bg=CARD)
    right = tk.Frame(main, bg=CARD)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

    # ---- Left: info + checks ----
    info_card = tk.Frame(left, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
    info_card.pack(fill="x", pady=(0, 10))

    tk.Label(info_card, text="File Info", bg=PANEL, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(
        anchor="w", padx=12, pady=(10, 6)
    )

    info_box = tk.Text(
        info_card,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT,
        font=("Consolas", 10),
        wrap="word",
        bd=0,
        height=8,
        highlightthickness=0,
    )
    info_box.pack(fill="x", padx=12, pady=(0, 12))
    info_box.config(state="disabled")

    checks_card = tk.Frame(left, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
    checks_card.pack(fill="both", expand=True)

    tk.Label(checks_card, text="Checks", bg=PANEL, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(
        anchor="w", padx=12, pady=(10, 6)
    )

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",
                    background=PANEL,
                    fieldbackground=PANEL,
                    foreground=TEXT,
                    rowheight=26,
                    bordercolor=BORDER,
                    borderwidth=0,
                    font=("Segoe UI", 10))
    style.configure("Treeview.Heading",
                    background=CARD,
                    foreground=TEXT,
                    relief="flat",
                    font=("Segoe UI", 10, "bold"))
    style.map("Treeview.Heading", background=[("active", CARD)])

    checks_tree = ttk.Treeview(checks_card, columns=("status", "check"), show="headings")
    checks_tree.heading("status", text="Status")
    checks_tree.heading("check", text="Check")
    checks_tree.column("status", width=90, anchor="center")
    checks_tree.column("check", width=360, anchor="w")

    checks_tree.tag_configure("pass", foreground=GOOD)
    checks_tree.tag_configure("fail", foreground=BAD)

    yscroll = ttk.Scrollbar(checks_card, orient="vertical", command=checks_tree.yview)
    checks_tree.configure(yscrollcommand=yscroll.set)

    checks_tree.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(0, 12))
    yscroll.pack(side="left", fill="y", padx=(6, 12), pady=(0, 12))

    # ---- Right: preview ----
    prev_card = tk.Frame(right, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
    prev_card.pack(fill="both", expand=True)

    tk.Label(prev_card, text="Preview", bg=PANEL, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(
        anchor="w", padx=12, pady=(10, 6)
    )

    preview_box = tk.Text(
        prev_card,
        bg=PANEL,
        fg=TEXT,
        insertbackground=TEXT,
        font=("Consolas", 10),
        wrap="word",
        bd=0,
        highlightthickness=0,
    )
    preview_scroll = ttk.Scrollbar(prev_card, orient="vertical", command=preview_box.yview)
    preview_box.configure(yscrollcommand=preview_scroll.set)

    preview_box.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(0, 12))
    preview_scroll.pack(side="left", fill="y", padx=(6, 12), pady=(0, 12))
    preview_box.config(state="disabled")

    # Initial placeholder
    set_status("Select a file, then click Test.", "info")

    root.mainloop()


# =========================
# تشغيل الواجهة
# =========================

if __name__ == "__main__":
    launch_gui()
