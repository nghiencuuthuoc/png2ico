import os
import sys
import json
import datetime as _dt
from dataclasses import dataclass
from typing import List, Optional, Tuple

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    from PIL import Image, ImageTk
except Exception as e:
    Image = None
    ImageTk = None
    _PIL_IMPORT_ERROR = e


# =========================
# PharmApp 2026 Light Theme
# =========================
BG = "#FFF7E9"
FG = "#2A2A2A"
SURFACE = "#F5E8D8"

PRIMARY = "#E89E3A"
PRIMARY_HOVER = "#D9892F"
PRIMARY_PRESSED = "#C8791E"
PRIMARY_DISABLED = SURFACE

SECONDARY_BG = SURFACE
SECONDARY_HOVER = "#EADBC6"

TREE_HEADING_BG = "#174349"
TREE_HEADING_FG = BG
TREE_SELECT_BG = "#F2C57B"
TREE_SELECT_FG = FG
TREE_STRIPE_EVEN = BG
TREE_STRIPE_ODD = SURFACE

ENTRY_BG = "#FFFDF8"


def apply_pharmapp_theme(root: tk.Tk) -> None:
    """
    Apply PharmApp 2026 Light theme for ttk widgets.
    Prefer ttk 'default', fallback to 'clam' if needed for consistent styling.
    """
    style = ttk.Style(root)

    # Prefer 'default'
    try:
        if "default" in style.theme_names():
            style.theme_use("default")
    except Exception:
        pass

    # macOS often ignores ttk button background unless using 'clam'
    if sys.platform == "darwin":
        if "clam" in style.theme_names():
            try:
                style.theme_use("clam")
            except Exception:
                pass

    # Heuristic fallback: if not mac but still want consistent background mapping, clam is safer
    # (keep as auto-fallback, not forced)
    if style.theme_use() == "default" and "clam" in style.theme_names():
        # Some 'default' variants ignore button background; clam is more reliable.
        # If user wants strict 'default', they can remove this fallback.
        try:
            style.configure("Test.TButton", background=PRIMARY)
            # If theme doesn't support background maps well, clam usually does.
            # We won't hard-switch here unless user is on Linux where default is weak.
            if sys.platform.startswith("linux"):
                style.theme_use("clam")
        except Exception:
            try:
                style.theme_use("clam")
            except Exception:
                pass

    # Base frames/labels
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=FG, font=("Arial", 11))
    style.configure("Title.TLabel", background=BG, foreground=FG, font=("Arial", 13, "bold"))
    style.configure("Muted.TLabel", background=BG, foreground="#6A6A6A", font=("Segoe UI", 9))

    # Surface variants
    style.configure("Surface.TFrame", background=SURFACE)
    style.configure("Surface.TLabel", background=SURFACE, foreground=FG, font=("Arial", 11))

    # Entry / Combobox
    style.configure("TEntry", padding=6)
    style.configure("TCombobox", padding=6)
    try:
        style.map("TEntry", fieldbackground=[("!disabled", ENTRY_BG)])
        style.map("TCombobox", fieldbackground=[("!disabled", ENTRY_BG)])
    except Exception:
        pass
    try:
        style.configure("TEntry", fieldbackground=ENTRY_BG)
        style.configure("TCombobox", fieldbackground=ENTRY_BG)
    except Exception:
        pass

    # Buttons
    style.configure(
        "Primary.TButton",
        font=("Arial", 10, "bold"),
        foreground="black",
        background=PRIMARY,
        padding=(12, 8),
        borderwidth=0,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Primary.TButton",
        background=[
            ("disabled", PRIMARY_DISABLED),
            ("pressed", PRIMARY_PRESSED),
            ("active", PRIMARY_HOVER),
            ("!disabled", PRIMARY),
        ],
        foreground=[("disabled", "#7A7A7A"), ("!disabled", "black")],
    )

    style.configure(
        "Secondary.TButton",
        font=("Arial", 10, "bold"),
        foreground=FG,
        background=SECONDARY_BG,
        padding=(12, 8),
        borderwidth=0,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Secondary.TButton",
        background=[
            ("disabled", SURFACE),
            ("pressed", "#E0CDB8"),
            ("active", SECONDARY_HOVER),
            ("!disabled", SECONDARY_BG),
        ],
        foreground=[("disabled", "#7A7A7A"), ("!disabled", FG)],
    )

    style.configure(
        "Donate.TButton",
        font=("Arial", 10, "bold"),
        foreground="black",
        background=PRIMARY,
        padding=(12, 8),
        borderwidth=0,
        relief="flat",
        focusthickness=0,
    )
    style.map(
        "Donate.TButton",
        background=[
            ("disabled", PRIMARY_DISABLED),
            ("pressed", PRIMARY_PRESSED),
            ("active", PRIMARY_HOVER),
            ("!disabled", PRIMARY),
        ]
    )

    # Notebook styling
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=SURFACE,
        foreground=FG,
        font=("Arial", 10, "bold"),
        padding=(14, 8),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", BG), ("active", "#F0E1D2"), ("!selected", SURFACE)],
        foreground=[("selected", FG), ("!selected", FG)],
    )

    # Treeview styling
    style.configure(
        "Treeview",
        font=("Arial", 10),
        rowheight=26,
        background=BG,
        fieldbackground=BG,
        foreground=FG,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background=TREE_HEADING_BG,
        foreground=TREE_HEADING_FG,
        font=("Arial", 10, "bold"),
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", TREE_SELECT_BG)],
        foreground=[("selected", TREE_SELECT_FG)],
    )


def apply_treeview_stripes(tree: ttk.Treeview) -> None:
    """
    Apply alternating row stripes: even BG, odd SURFACE.
    Call after inserting/updating rows.
    """
    tree.tag_configure("even", background=TREE_STRIPE_EVEN)
    tree.tag_configure("odd", background=TREE_STRIPE_ODD)
    for i, iid in enumerate(tree.get_children("")):
        tree.item(iid, tags=("even" if i % 2 == 0 else "odd",))


# =========================
# Utilities (cross-platform)
# =========================
STATE_FILE = "png2ico_state.json"
APP_TITLE = "PNG → ICO Converter (PharmApp 2026 Light)"


def resource_path(rel_path: str) -> str:
    """
    Resolve resources both in dev and when frozen by PyInstaller.
    """
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)


def script_dir() -> str:
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except Exception:
        return os.getcwd()


def state_path() -> str:
    return os.path.join(script_dir(), STATE_FILE)


def load_state() -> dict:
    p = state_path()
    if not os.path.exists(p):
        return {}
    try:
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(state: dict) -> None:
    p = state_path()
    tmp = p + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        os.replace(tmp, p)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass


def ensure_pil_or_warn() -> bool:
    if Image is None or ImageTk is None:
        messagebox.showerror(
            "Missing dependency",
            "Pillow (PIL) is not available.\n\nInstall:\n  pip install pillow\nor\n  conda install pillow\n\n"
            f"Import error:\n{_PIL_IMPORT_ERROR}"
        )
        return False
    return True


def parse_sizes(s: str) -> List[int]:
    parts = [x.strip() for x in s.replace(";", ",").split(",") if x.strip()]
    out: List[int] = []
    for p in parts:
        try:
            v = int(p)
            if 1 <= v <= 1024:
                out.append(v)
        except Exception:
            continue
    return sorted(list(dict.fromkeys(out)))


def is_png_file(p: str) -> bool:
    return p.lower().endswith(".png") and os.path.isfile(p)


def load_png(path: str) -> "Image.Image":
    img = Image.open(path)
    return img.convert("RGBA")


def hex_to_rgba(hex_color: str) -> Tuple[int, int, int, int]:
    hc = hex_color.strip().lstrip("#")
    if len(hc) != 6:
        return (255, 255, 255, 255)
    try:
        r = int(hc[0:2], 16)
        g = int(hc[2:4], 16)
        b = int(hc[4:6], 16)
        return (r, g, b, 255)
    except Exception:
        return (255, 255, 255, 255)


def pad_to_square_rgba(img: "Image.Image", margin_pct: int, background_mode: str, solid_bg_hex: str) -> "Image.Image":
    w, h = img.size
    side = max(w, h)

    margin_pct = max(0, min(40, int(margin_pct)))
    side_with_margin = int(round(side * (1.0 + margin_pct / 100.0)))
    side_with_margin = max(side_with_margin, side)

    if background_mode == "solid":
        bg = Image.new("RGBA", (side_with_margin, side_with_margin), hex_to_rgba(solid_bg_hex))
    else:
        bg = Image.new("RGBA", (side_with_margin, side_with_margin), (0, 0, 0, 0))

    x = (side_with_margin - w) // 2
    y = (side_with_margin - h) // 2
    bg.alpha_composite(img, (x, y))
    return bg


@dataclass
class ConvertOptions:
    sizes: List[int]
    pad_to_square: bool
    pad_margin_pct: int
    background_mode: str  # "transparent" | "solid"
    solid_bg_hex: str


def make_base_image(img: "Image.Image", opts: ConvertOptions) -> "Image.Image":
    if opts.pad_to_square:
        img2 = pad_to_square_rgba(img, opts.pad_margin_pct, opts.background_mode, opts.solid_bg_hex)
    else:
        img2 = img

    # Ensure base is at least as large as max icon size
    max_size = max(opts.sizes) if opts.sizes else 256
    w, h = img2.size
    side = max(w, h)
    if side < max_size:
        # If square, upscale to exact max_size
        if w == h:
            img2 = img2.resize((max_size, max_size), Image.LANCZOS)
        else:
            # keep aspect ratio
            nw = int(max_size * w / side)
            nh = int(max_size * h / side)
            img2 = img2.resize((max(1, nw), max(1, nh)), Image.LANCZOS)
    return img2


def save_ico_single(png_path: str, ico_path: str, opts: ConvertOptions) -> None:
    img = load_png(png_path)
    base = make_base_image(img, opts)
    sizes = [(s, s) for s in opts.sizes]
    os.makedirs(os.path.dirname(ico_path) or ".", exist_ok=True)
    base.save(ico_path, format="ICO", sizes=sizes)


# =========================
# App
# =========================
class Png2IcoApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        # Must call theme right after creating root
        apply_pharmapp_theme(self)

        self.title(APP_TITLE)
        self.configure(bg=BG)
        self.minsize(900, 600)

        # Window icon (png)
        self._set_window_icon()

        self.state_data = load_state()

        self.selected_png: Optional[str] = None
        self.preview_imgtk: Optional["ImageTk.PhotoImage"] = None

        self._build_ui()
        self._restore_state()

    def _set_window_icon(self) -> None:
        try:
            icon_png = resource_path("nct_logo.png")
            if os.path.exists(icon_png):
                img = tk.PhotoImage(file=icon_png)
                self.iconphoto(True, img)
        except Exception:
            pass

    def _link_label(self, parent: ttk.Frame, text: str, url: str) -> ttk.Label:
        import webbrowser

        lbl = ttk.Label(parent, text=text, style="Muted.TLabel", cursor="hand2")
        def _open(_evt=None):
            webbrowser.open_new_tab(url)
        lbl.bind("<Button-1>", _open)
        return lbl

    def _build_footer_singleline(self, parent: ttk.Frame):
        import webbrowser  # make sure this import exists

        ttk.Separator(parent, orient="horizontal").grid(row=0, column=0, columnspan=3, sticky="ew", pady=(6, 8))
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=0)
        parent.grid_columnconfigure(2, weight=0)

        left = ttk.Frame(parent)
        left.grid(row=1, column=0, sticky="w")

        def dot():
            ttk.Label(left, text=" • ", style="Muted.TLabel", font=("Segoe UI", 9)).pack(side="left")

        def bar():
            ttk.Label(left, text=" | ", style="Muted.TLabel", font=("Segoe UI", 9)).pack(side="left")

        ttk.Label(left, text="© 2009-2026", style="Muted.TLabel", font=("Segoe UI", 9)).pack(side="left"); dot()
        ttk.Label(left, text="🥣 Pharma R&D Platforms", style="Muted.TLabel", font=("Segoe UI", 9)).pack(side="left"); dot()
        ttk.Label(left, text="🧠 PharmApp", style="Muted.TLabel", font=("Segoe UI", 9)).pack(side="left"); dot()
        ttk.Label(
            left, text="Discover • Design • Develop • Validate • Deliver",
            style="Muted.TLabel", font=("Segoe UI", 9)
        ).pack(side="left"); bar()
        self._link_label(left, "www.nghiencuuthuoc.com", "https://www.nghiencuuthuoc.com").pack(side="left"); bar()
        self._link_label(left, "Zalo: +84888999311", "https://zalo.me/84888999311").pack(side="left"); bar()
        self._link_label(left, "www.pharmapp.dev", "https://www.pharmapp.dev").pack(side="left")

        right = ttk.Frame(parent)
        right.grid(row=1, column=2, sticky="e")

        ttk.Button(
            right, text="💝 Donate NCT", style="Donate.TButton",
            command=lambda: webbrowser.open_new_tab("https://www.nghiencuuthuoc.com/p/donate.html")
        ).pack(side="right", padx=(0, 6))

        ttk.Button(
            right, text="💙 Donate to PharmApp", style="Donate.TButton",
            command=lambda: webbrowser.open_new_tab("https://www.pharmapp.dev/Donate")
        ).pack(side="right")

    def _build_ui(self) -> None:
        root = ttk.Frame(self)
        root.pack(fill="both", expand=True, padx=14, pady=12)

        # Header
        header = ttk.Frame(root)
        header.pack(fill="x")
        ttk.Label(header, text="PNG → ICO Converter", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="(multi-size .ico • preview • batch • history)", style="TLabel").pack(side="left", padx=10)

        # Notebook
        self.nb = ttk.Notebook(root)
        self.nb.pack(fill="both", expand=True, pady=(10, 0))

        self.tab_convert = ttk.Frame(self.nb)
        self.tab_history = ttk.Frame(self.nb)

        self.nb.add(self.tab_convert, text="Converter")
        self.nb.add(self.tab_history, text="History")

        # --- Converter tab layout (left preview, right controls) ---
        main = ttk.Frame(self.tab_convert)
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right = ttk.Frame(main, style="Surface.TFrame")
        right.pack(side="right", fill="y")

        # Preview canvas
        pv_wrap = ttk.Frame(left)
        pv_wrap.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(pv_wrap, bg="white", highlightthickness=1, highlightbackground="#E0E0E0")
        self.canvas.pack(fill="both", expand=True)

        # Log
        log_wrap = ttk.Frame(left)
        log_wrap.pack(fill="x", pady=(10, 0))
        ttk.Label(log_wrap, text="Log:", style="TLabel").pack(anchor="w")
        self.log_text = tk.Text(log_wrap, height=6, wrap="word")
        self.log_text.pack(fill="x")
        self._log("Ready.")

        # Controls
        ctrl = ttk.Frame(right, padding=12, style="Surface.TFrame")
        ctrl.pack(fill="y")

        ttk.Label(ctrl, text="Input", style="Surface.TLabel").pack(anchor="w")
        self.in_var = tk.StringVar(value="")
        row_in = ttk.Frame(ctrl, style="Surface.TFrame")
        row_in.pack(fill="x", pady=(6, 10))
        ttk.Entry(row_in, textvariable=self.in_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row_in, text="Browse PNG", style="Primary.TButton", command=self.on_browse_png).pack(side="left", padx=6)

        ttk.Separator(ctrl).pack(fill="x", pady=8)

        ttk.Label(ctrl, text="Mode", style="Surface.TLabel").pack(anchor="w")
        self.mode_var = tk.StringVar(value="single")
        row_mode = ttk.Frame(ctrl, style="Surface.TFrame")
        row_mode.pack(fill="x", pady=(6, 10))
        ttk.Radiobutton(row_mode, text="Single", variable=self.mode_var, value="single", command=self.on_mode_change).pack(side="left")
        ttk.Radiobutton(row_mode, text="Batch folder", variable=self.mode_var, value="batch", command=self.on_mode_change).pack(side="left", padx=10)

        self.batch_folder_var = tk.StringVar(value="")
        row_batch = ttk.Frame(ctrl, style="Surface.TFrame")
        row_batch.pack(fill="x", pady=(0, 10))
        self.batch_entry = ttk.Entry(row_batch, textvariable=self.batch_folder_var)
        self.batch_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(row_batch, text="Browse Folder", style="Secondary.TButton", command=self.on_browse_folder).pack(side="left", padx=6)

        ttk.Separator(ctrl).pack(fill="x", pady=8)

        ttk.Label(ctrl, text="Options", style="Surface.TLabel").pack(anchor="w")

        self.sizes_var = tk.StringVar(value="16,24,32,48,64,128,256")
        row_sizes = ttk.Frame(ctrl, style="Surface.TFrame")
        row_sizes.pack(fill="x", pady=(6, 6))
        ttk.Label(row_sizes, text="Sizes:", style="Surface.TLabel").pack(side="left")
        ttk.Entry(row_sizes, textvariable=self.sizes_var, width=26).pack(side="left", padx=8, fill="x", expand=True)

        self.pad_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(ctrl, text="Pad to square (recommended)", variable=self.pad_var, command=self.on_option_change).pack(anchor="w")

        self.margin_var = tk.IntVar(value=8)
        row_margin = ttk.Frame(ctrl, style="Surface.TFrame")
        row_margin.pack(fill="x", pady=(6, 6))
        ttk.Label(row_margin, text="Margin %:", style="Surface.TLabel").pack(side="left")
        ttk.Spinbox(row_margin, from_=0, to=40, textvariable=self.margin_var, width=6, command=self.on_option_change).pack(side="left", padx=8)

        ttk.Label(ctrl, text="Background", style="Surface.TLabel").pack(anchor="w", pady=(6, 0))
        self.bg_mode_var = tk.StringVar(value="transparent")
        row_bg = ttk.Frame(ctrl, style="Surface.TFrame")
        row_bg.pack(fill="x", pady=(6, 6))
        ttk.Radiobutton(row_bg, text="Transparent", variable=self.bg_mode_var, value="transparent", command=self.on_option_change).pack(side="left")
        ttk.Radiobutton(row_bg, text="Solid", variable=self.bg_mode_var, value="solid", command=self.on_option_change).pack(side="left", padx=10)

        self.solid_hex_var = tk.StringVar(value="#FFFFFF")
        row_hex = ttk.Frame(ctrl, style="Surface.TFrame")
        row_hex.pack(fill="x", pady=(2, 10))
        ttk.Label(row_hex, text="Solid HEX:", style="Surface.TLabel").pack(side="left")
        ttk.Entry(row_hex, textvariable=self.solid_hex_var, width=10).pack(side="left", padx=8)

        ttk.Separator(ctrl).pack(fill="x", pady=8)

        ttk.Label(ctrl, text="Output", style="Surface.TLabel").pack(anchor="w")
        self.out_var = tk.StringVar(value="")
        row_out = ttk.Frame(ctrl, style="Surface.TFrame")
        row_out.pack(fill="x", pady=(6, 10))
        ttk.Entry(row_out, textvariable=self.out_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row_out, text="Browse", style="Secondary.TButton", command=self.on_browse_output).pack(side="left", padx=6)

        # Actions
        row_act = ttk.Frame(ctrl, style="Surface.TFrame")
        row_act.pack(fill="x", pady=(6, 0))
        ttk.Button(row_act, text="Generate ICO", style="Primary.TButton", command=self.on_generate).pack(side="left", fill="x", expand=True)
        ttk.Button(row_act, text="Clear", style="Secondary.TButton", command=self.on_clear).pack(side="left", padx=8)

        # --- History tab (Treeview + stripes) ---
        hist_wrap = ttk.Frame(self.tab_history)
        hist_wrap.pack(fill="both", expand=True, padx=10, pady=10)

        ttk.Label(hist_wrap, text="Conversion History", style="Title.TLabel").pack(anchor="w", pady=(0, 8))

        cols = ("time", "mode", "input", "output", "result")
        self.tree = ttk.Treeview(hist_wrap, columns=cols, show="headings")
        self.tree.pack(fill="both", expand=True)

        self.tree.heading("time", text="Time")
        self.tree.heading("mode", text="Mode")
        self.tree.heading("input", text="Input")
        self.tree.heading("output", text="Output")
        self.tree.heading("result", text="Result")

        self.tree.column("time", width=150, anchor="w")
        self.tree.column("mode", width=90, anchor="w")
        self.tree.column("input", width=320, anchor="w")
        self.tree.column("output", width=320, anchor="w")
        self.tree.column("result", width=90, anchor="w")

        btn_row = ttk.Frame(hist_wrap)
        btn_row.pack(fill="x", pady=(8, 0))
        ttk.Button(btn_row, text="Refresh Stripes", style="Secondary.TButton",
                   command=lambda: apply_treeview_stripes(self.tree)).pack(side="left")
        ttk.Button(btn_row, text="Clear History", style="Secondary.TButton",
                   command=self.on_clear_history).pack(side="left", padx=8)

        # Footer
        footer = ttk.Frame(root)
        footer.pack(fill="x", pady=(10, 0))
        self._build_footer_singleline(footer)

        self.on_mode_change()

    # --------------------
    # State & logging
    # --------------------
    def _persist_state(self) -> None:
        self.state_data["last_png"] = self.in_var.get().strip()
        self.state_data["last_out"] = self.out_var.get().strip()
        self.state_data["sizes"] = self.sizes_var.get().strip()
        self.state_data["pad_to_square"] = bool(self.pad_var.get())
        self.state_data["pad_margin_pct"] = int(self.margin_var.get())
        self.state_data["background_mode"] = self.bg_mode_var.get()
        self.state_data["solid_bg_hex"] = self.solid_hex_var.get().strip()
        self.state_data["mode"] = self.mode_var.get()
        self.state_data["batch_folder"] = self.batch_folder_var.get().strip()
        self.state_data.setdefault("history", [])
        save_state(self.state_data)

    def _restore_state(self) -> None:
        s = self.state_data
        self.sizes_var.set(s.get("sizes", "16,24,32,48,64,128,256"))
        self.pad_var.set(bool(s.get("pad_to_square", True)))
        self.margin_var.set(int(s.get("pad_margin_pct", 8)))
        self.bg_mode_var.set(s.get("background_mode", "transparent"))
        self.solid_hex_var.set(s.get("solid_bg_hex", "#FFFFFF"))
        self.mode_var.set(s.get("mode", "single"))
        self.batch_folder_var.set(s.get("batch_folder", ""))

        last_png = s.get("last_png", "")
        if last_png and os.path.isfile(last_png):
            self.in_var.set(last_png)
            self.selected_png = last_png
            self._load_preview(last_png)
            last_out = s.get("last_out", "")
            self.out_var.set(last_out if last_out else self._default_out_path(last_png))

        self._load_history_into_tree()
        self.on_mode_change()

    def _log(self, msg: str) -> None:
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")

    def _default_out_path(self, png_path: str) -> str:
        base, _ = os.path.splitext(png_path)
        return base + ".ico"

    def _now_str(self) -> str:
        return _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _add_history(self, mode: str, inp: str, outp: str, result: str) -> None:
        h = self.state_data.setdefault("history", [])
        h.append({
            "time": self._now_str(),
            "mode": mode,
            "input": inp,
            "output": outp,
            "result": result
        })
        # keep last 300 rows
        if len(h) > 300:
            del h[: len(h) - 300]
        self._persist_state()
        self._load_history_into_tree()

    def _load_history_into_tree(self) -> None:
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)

        h = self.state_data.get("history", [])
        for row in h:
            self.tree.insert("", "end", values=(
                row.get("time", ""),
                row.get("mode", ""),
                row.get("input", ""),
                row.get("output", ""),
                row.get("result", ""),
            ))
        apply_treeview_stripes(self.tree)

    # --------------------
    # Options
    # --------------------
    def _current_options(self) -> ConvertOptions:
        sizes = parse_sizes(self.sizes_var.get())
        if not sizes:
            sizes = [16, 24, 32, 48, 64, 128, 256]

        solid = self.solid_hex_var.get().strip()
        if solid and not solid.startswith("#"):
            solid = "#" + solid

        return ConvertOptions(
            sizes=sizes,
            pad_to_square=bool(self.pad_var.get()),
            pad_margin_pct=int(self.margin_var.get()),
            background_mode=self.bg_mode_var.get() if self.bg_mode_var.get() in ("transparent", "solid") else "transparent",
            solid_bg_hex=solid or "#FFFFFF",
        )

    # --------------------
    # Preview
    # --------------------
    def _load_preview(self, png_path: str) -> None:
        if not ensure_pil_or_warn():
            return
        try:
            img = load_png(png_path)
            cw = max(300, self.canvas.winfo_width())
            ch = max(300, self.canvas.winfo_height())
            w, h = img.size
            scale = min(cw / w, ch / h, 1.0)
            dw, dh = max(1, int(w * scale)), max(1, int(h * scale))
            disp = img.resize((dw, dh), Image.LANCZOS)
            self.preview_imgtk = ImageTk.PhotoImage(disp)
            self.canvas.delete("all")
            self.canvas.create_image(cw // 2, ch // 2, image=self.preview_imgtk, anchor="center")
            self._log(f"Loaded: {png_path} ({w}x{h})")
        except Exception as e:
            messagebox.showerror("Preview error", f"Cannot load image:\n{e}")

    # --------------------
    # UI actions
    # --------------------
    def on_browse_png(self) -> None:
        if not ensure_pil_or_warn():
            return
        init_dir = os.path.dirname(self.in_var.get()) if self.in_var.get() else self.state_data.get("last_dir", "")
        path = filedialog.askopenfilename(
            title="Select PNG",
            filetypes=[("PNG images", "*.png"), ("All files", "*.*")],
            initialdir=init_dir if os.path.isdir(init_dir) else None
        )
        if not path:
            return
        if not is_png_file(path):
            messagebox.showwarning("Invalid file", "Please select a .png file.")
            return

        self.selected_png = path
        self.in_var.set(path)
        self.state_data["last_dir"] = os.path.dirname(path)
        self._load_preview(path)

        if self.mode_var.get() == "single":
            self.out_var.set(self._default_out_path(path))

        self._persist_state()

    def on_browse_folder(self) -> None:
        init_dir = self.batch_folder_var.get().strip() or self.state_data.get("last_batch_dir", "")
        folder = filedialog.askdirectory(title="Select folder of PNGs", initialdir=init_dir if os.path.isdir(init_dir) else None)
        if not folder:
            return
        self.batch_folder_var.set(folder)
        self.state_data["last_batch_dir"] = folder
        self._log(f"Batch folder: {folder}")
        if self.mode_var.get() == "batch" and not self.out_var.get().strip():
            self.out_var.set(folder)
        self._persist_state()

    def on_browse_output(self) -> None:
        mode = self.mode_var.get()
        if mode == "batch":
            init_dir = self.out_var.get().strip() or self.batch_folder_var.get().strip() or self.state_data.get("last_out_dir", "")
            folder = filedialog.askdirectory(title="Select output folder", initialdir=init_dir if os.path.isdir(init_dir) else None)
            if folder:
                self.out_var.set(folder)
                self.state_data["last_out_dir"] = folder
                self._persist_state()
            return

        init_dir = os.path.dirname(self.out_var.get()) if self.out_var.get() else self.state_data.get("last_out_dir", "")
        path = filedialog.asksaveasfilename(
            title="Save ICO as",
            defaultextension=".ico",
            filetypes=[("Windows Icon", "*.ico")],
            initialdir=init_dir if os.path.isdir(init_dir) else None
        )
        if path:
            if not path.lower().endswith(".ico"):
                path += ".ico"
            self.out_var.set(path)
            self.state_data["last_out_dir"] = os.path.dirname(path)
            self._persist_state()

    def on_mode_change(self) -> None:
        is_batch = (self.mode_var.get() == "batch")
        try:
            self.batch_entry.configure(state=("normal" if is_batch else "disabled"))
        except Exception:
            pass

        # Sensible defaults
        if is_batch:
            if not self.out_var.get().strip():
                bf = self.batch_folder_var.get().strip()
                self.out_var.set(bf if bf else "")
        else:
            p = self.in_var.get().strip()
            if p and os.path.isfile(p):
                if (not self.out_var.get().strip()) or os.path.isdir(self.out_var.get().strip()):
                    self.out_var.set(self._default_out_path(p))

        self._persist_state()

    def on_option_change(self) -> None:
        self._persist_state()

    def on_generate(self) -> None:
        if not ensure_pil_or_warn():
            return

        opts = self._current_options()
        mode = self.mode_var.get()

        if mode == "single":
            png_path = self.in_var.get().strip()
            if not is_png_file(png_path):
                messagebox.showwarning("Missing input", "Select a valid PNG file first.")
                return

            out_path = self.out_var.get().strip() or self._default_out_path(png_path)
            if os.path.isdir(out_path):
                out_path = os.path.join(out_path, os.path.basename(self._default_out_path(png_path)))
            if not out_path.lower().endswith(".ico"):
                out_path += ".ico"

            try:
                self._log(f"Generating ICO -> {out_path}")
                save_ico_single(png_path, out_path, opts)
                self._log("Done ✅")
                messagebox.showinfo("Success", f"ICO generated:\n{out_path}")
                self.out_var.set(out_path)
                self._add_history("single", png_path, out_path, "OK")
            except Exception as e:
                self._log(f"Error: {e}")
                messagebox.showerror("Conversion error", f"Failed to generate ICO:\n{e}")
                self._add_history("single", png_path, out_path, "FAIL")
            return

        # Batch
        folder = self.batch_folder_var.get().strip()
        if not folder or not os.path.isdir(folder):
            messagebox.showwarning("Missing folder", "Select a valid folder for batch conversion.")
            return

        out_folder = self.out_var.get().strip() or folder
        if not os.path.isdir(out_folder):
            try:
                os.makedirs(out_folder, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Output error", f"Cannot create output folder:\n{e}")
                return

        pngs = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".png")]
        pngs = [p for p in pngs if os.path.isfile(p)]
        if not pngs:
            messagebox.showinfo("No PNG found", "No .png files found in the selected folder.")
            return

        ok = 0
        fail = 0
        self._log(f"Batch converting {len(pngs)} PNG files...")
        for p in pngs:
            base = os.path.splitext(os.path.basename(p))[0]
            out_path = os.path.join(out_folder, base + ".ico")
            try:
                save_ico_single(p, out_path, opts)
                ok += 1
                self._add_history("batch", p, out_path, "OK")
            except Exception as e:
                fail += 1
                self._log(f"Failed: {os.path.basename(p)} -> {e}")
                self._add_history("batch", p, out_path, "FAIL")

        self._log(f"Batch done ✅  success={ok}, failed={fail}")
        messagebox.showinfo("Batch result", f"Batch done.\nSuccess: {ok}\nFailed: {fail}\nOutput: {out_folder}")
        self._persist_state()

    def on_clear(self) -> None:
        self.in_var.set("")
        self.out_var.set("")
        self.selected_png = None
        self.canvas.delete("all")
        self._log("Cleared.")
        self._persist_state()

    def on_clear_history(self) -> None:
        self.state_data["history"] = []
        self._persist_state()
        self._load_history_into_tree()


def main() -> None:
    app = Png2IcoApp()
    app.mainloop()


if __name__ == "__main__":
    main()
