import tkinter as tk
from tkinter import ttk, messagebox
from deep_translator import GoogleTranslator
import threading

LANGUAGES = {
    "Auto Detect": "auto",
    "Urdu": "ur",
    "English": "en",
    "Arabic": "ar",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Hindi": "hi",
    "Chinese (Simplified)": "zh-CN",
    "Japanese": "ja",
    "Korean": "ko",
    "Turkish": "tr",
    "Russian": "ru",
    "Italian": "it",
    "Portuguese": "pt",
}

BG_DARK     = "#0d0d1a"
BG_CARD     = "#13132b"
BG_INPUT    = "#1a1a35"
ACCENT_BLUE = "#4f8ef7"
ACCENT_PURP = "#9b59f7"
ACCENT_GRAD = "#6c63ff"
TEXT_WHITE  = "#f0f0ff"
TEXT_MUTED  = "#8888bb"
BTN_TRANS   = "#4f8ef7"
BTN_COPY    = "#2a2a4a"
BTN_SWAP    = "#6c63ff"
SUCCESS_GRN = "#4ecca3"
BORDER      = "#2a2a50"

class TranslationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✦ AI Language Translator — CodeAlpha")
        self.root.geometry("700x780")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)
        self.root.minsize(600, 700)
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Custom.TCombobox",
            fieldbackground=BG_INPUT, background=BG_INPUT,
            foreground=TEXT_WHITE, arrowcolor=ACCENT_BLUE,
            bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
            selectbackground=ACCENT_GRAD, selectforeground=TEXT_WHITE, padding=6)
        self.style.map("Custom.TCombobox",
            fieldbackground=[("readonly", BG_INPUT)],
            foreground=[("readonly", TEXT_WHITE)])
        self.translating = False
        self.build_ui()

    def _card(self, parent):
        return tk.Frame(parent, bg=BG_CARD,
                        highlightthickness=1,
                        highlightbackground=BORDER,
                        highlightcolor=ACCENT_BLUE)

    def _hover(self, widget, normal, hover):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover))
        widget.bind("<Leave>", lambda e: widget.config(bg=normal))

    def build_ui(self):
        header = tk.Frame(self.root, bg=BG_DARK)
        header.pack(fill="x", padx=30, pady=(22, 0))
        tk.Label(header, text="✦  AI Language Translator",
                 font=("Segoe UI", 22, "bold"),
                 bg=BG_DARK, fg=TEXT_WHITE).pack(side="left")
        tk.Label(header, text="CodeAlpha",
                 font=("Segoe UI", 10),
                 bg=BG_DARK, fg=ACCENT_PURP).pack(side="right", pady=8)
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=30, pady=(10, 16))

        sel_frame = tk.Frame(self.root, bg=BG_DARK)
        sel_frame.pack(fill="x", padx=30)
        lang_names = list(LANGUAGES.keys())

        from_card = self._card(sel_frame)
        from_card.pack(side="left", expand=True, fill="x")
        tk.Label(from_card, text="FROM", font=("Segoe UI", 8, "bold"),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w", padx=10, pady=(8,2))
        self.src_lang = ttk.Combobox(from_card, values=lang_names,
                                     style="Custom.TCombobox", state="readonly", width=18)
        self.src_lang.set("Auto Detect")
        self.src_lang.pack(padx=10, pady=(0,10), fill="x")

        self.swap_btn = tk.Button(sel_frame, text="⇄",
                                  font=("Segoe UI", 14, "bold"),
                                  bg=BTN_SWAP, fg=TEXT_WHITE, relief="flat",
                                  cursor="hand2", width=3,
                                  command=self.swap_languages,
                                  activebackground=ACCENT_PURP, activeforeground=TEXT_WHITE)
        self.swap_btn.pack(side="left", padx=10, pady=4)
        self._hover(self.swap_btn, BTN_SWAP, ACCENT_PURP)

        to_card = self._card(sel_frame)
        to_card.pack(side="left", expand=True, fill="x")
        tk.Label(to_card, text="TO", font=("Segoe UI", 8, "bold"),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w", padx=10, pady=(8,2))
        self.tgt_lang = ttk.Combobox(to_card,
                                     values=[l for l in lang_names if l != "Auto Detect"],
                                     style="Custom.TCombobox", state="readonly", width=18)
        self.tgt_lang.set("Urdu")
        self.tgt_lang.pack(padx=10, pady=(0,10), fill="x")

        in_card = self._card(self.root)
        in_card.pack(fill="both", expand=True, padx=30, pady=(14, 6))
        tk.Label(in_card, text="✏  Enter Text", font=("Segoe UI", 9),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w", padx=12, pady=(8,2))
        self.input_text = tk.Text(in_card, height=7, font=("Segoe UI", 11),
                                  bg=BG_INPUT, fg=TEXT_WHITE, insertbackground=ACCENT_BLUE,
                                  relief="flat", wrap="word", padx=10, pady=8,
                                  highlightthickness=1, highlightbackground=BORDER,
                                  highlightcolor=ACCENT_BLUE)
        self.input_text.pack(padx=10, pady=(0,10), fill="both", expand=True)

        out_card = self._card(self.root)
        out_card.pack(fill="both", expand=True, padx=30, pady=(0, 6))
        tk.Label(out_card, text="🌐  Translation", font=("Segoe UI", 9),
                 bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w", padx=12, pady=(8,2))
        self.output_text = tk.Text(out_card, height=7, font=("Segoe UI", 11),
                                   bg=BG_INPUT, fg=SUCCESS_GRN, insertbackground=ACCENT_BLUE,
                                   relief="flat", wrap="word", padx=10, pady=8,
                                   highlightthickness=1, highlightbackground=BORDER,
                                   highlightcolor=ACCENT_PURP, state="disabled")
        self.output_text.pack(padx=10, pady=(0,10), fill="both", expand=True)

        btn_row = tk.Frame(self.root, bg=BG_DARK)
        btn_row.pack(pady=12)
        self.translate_btn = tk.Button(btn_row, text="  ✦  Translate  ",
                                       font=("Segoe UI", 13, "bold"),
                                       bg=BTN_TRANS, fg=TEXT_WHITE, relief="flat",
                                       cursor="hand2", padx=28, pady=10,
                                       command=self.translate_async,
                                       activebackground=ACCENT_GRAD, activeforeground=TEXT_WHITE)
        self.translate_btn.pack(side="left", padx=10)
        self._hover(self.translate_btn, BTN_TRANS, ACCENT_GRAD)

        self.copy_btn = tk.Button(btn_row, text="  ⎘  Copy Result  ",
                                  font=("Segoe UI", 11),
                                  bg=BTN_COPY, fg=TEXT_WHITE, relief="flat",
                                  cursor="hand2", padx=18, pady=10,
                                  command=self.copy_text,
                                  activebackground="#3a3a6a", activeforeground=TEXT_WHITE)
        self.copy_btn.pack(side="left", padx=10)
        self._hover(self.copy_btn, BTN_COPY, "#3a3a6a")

        self.status_var = tk.StringVar(value="Ready to translate ✦")
        tk.Label(self.root, textvariable=self.status_var,
                 font=("Segoe UI", 9), bg=BG_DARK, fg=TEXT_MUTED).pack(pady=(0, 10))

    def swap_languages(self):
        src = self.src_lang.get()
        tgt = self.tgt_lang.get()
        if src == "Auto Detect":
            return
        self.src_lang.set(tgt)
        self.tgt_lang.set(src)

    def translate_async(self):
        if self.translating:
            return
        self.translating = True
        self.translate_btn.config(text="  ⏳  Translating…  ", state="disabled")
        self.status_var.set("Translating… please wait")
        threading.Thread(target=self._do_translate, daemon=True).start()

    def _do_translate(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            self.root.after(0, lambda: messagebox.showwarning("Empty!", "Please enter some text first."))
            self.root.after(0, self._reset_btn)
            return
        src = LANGUAGES.get(self.src_lang.get(), "auto")
        tgt = LANGUAGES.get(self.tgt_lang.get(), "en")
        try:
            result = GoogleTranslator(source=src, target=tgt).translate(text)
            def update():
                self.output_text.config(state="normal")
                self.output_text.delete("1.0", tk.END)
                self.output_text.insert("1.0", result)
                self.output_text.config(state="disabled")
                self.status_var.set("✔  Translation complete")
            self.root.after(0, update)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Translation failed:\n{e}"))
            self.root.after(0, lambda: self.status_var.set("✘  Translation failed"))
        self.root.after(0, self._reset_btn)

    def _reset_btn(self):
        self.translate_btn.config(text="  ✦  Translate  ", state="normal")
        self.translating = False

    def copy_text(self):
        result = self.output_text.get("1.0", tk.END).strip()
        if not result:
            messagebox.showwarning("Nothing to copy!", "Translate something first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(result)
        self.status_var.set("⎘  Copied to clipboard!")

if __name__ == "__main__":
    root = tk.Tk()
    app = TranslationApp(root)
    root.mainloop()