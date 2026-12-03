import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import random
import re
import base64
import hashlib
import webbrowser

# ==============================================================================
# AVISO DE PROPRIEDADE INTELECTUAL E DIREITOS AUTORAIS
# Software desenvolvido por R.S.R / Ronier (https://github.com/profgeografo1).
# A remoção, ocultação ou adulteração dos créditos de autoria no rodapé
# viola os termos de uso e aciona o bloqueio automático de integridade.
# ==============================================================================

STORAGE_FILE = "sorteador_grupos_etapas_v1.json"


class SorteadorGruposApp:
    # Dados de autoria codificados em Base64 ("Agradeço por usar nossa roleta de sorteamento rápido - ")
    __BRAND_PREFIX_B64 = "QWdyYWRlw6dvIHBvciB1c2FyIG5vc3NhIHJvbGV0YSBkZSBzb3J0ZWFtZW50byByw6FwaWRvIC0g"
    __BRAND_URL_B64 = "aHR0cHM6Ly9naXRodWIuY29tL3Byb2ZnZW9ncmFmbzE="

    def __init__(self, root):
        self.root = root
        self.root.title("Sorteador Modular de Grupos e Assuntos - R.S.R")
        self.root.geometry("1160x760")
        self.root.minsize(960, 660)
        self.root.configure(bg="#020617")  # slate-950

        # Decodificação e cálculo da assinatura esperada
        raw_txt = base64.b64decode(self.__BRAND_PREFIX_B64).decode("utf-8")
        self._brand_text = raw_txt[0].upper() + raw_txt[1:]
        self._brand_url = base64.b64decode(self.__BRAND_URL_B64).decode("utf-8")
        self._expected_digest = hashlib.sha256(
            (self._brand_text + self._brand_url).encode("utf-8")
        ).hexdigest()
        self._tampered = False
        self._updating_ui = False

        # Carregar estado persistente
        self.state = self.load_state()

        self.setup_styles()
        self.build_ui()
        self.render_all()
        self._start_integrity_watchdog()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground="#020617",
            background="#1e293b",
            foreground="#f8fafc",
            arrowcolor="#94a3b8",
            bordercolor="#334155"
        )

    # --- Persistência e Estado Padrão ---
    def create_default_state(self):
        return {
            "activeStageId": "stage-1",
            "stages": [
                {
                    "id": "stage-1",
                    "name": "Etapa 1 - Projeto",
                    "studentsText": (
                        "Ana Clara\nBruno Silva\nCarla Mendes\nDiego Rocha\n"
                        "Eduarda Lima\nFelipe Alves\nGabriela Costa\nHenrique Dias\n"
                        "Isabela Martins\nJoão Pedro\nLarissa Souza\nLucas Ferreira"
                    ),
                    "topicsText": (
                        "Inteligência Artificial na Educação\n"
                        "Energias Renováveis\n"
                        "Segurança Cibernética\n"
                        "Computação em Nuvem"
                    ),
                    "allowRepeatTopics": False,
                    "sizeMode": "fixed",
                    "groupSize": 3,
                    "remainderRule": "distribute",
                    "customSizes": "4, 4, 4",
                    "groups": [],
                    "unassigned": []
                },
                {
                    "id": "stage-2",
                    "name": "Etapa 2 - Debate (Independente)",
                    "studentsText": (
                        "Ana Clara\nBruno Silva\nCarla Mendes\nDiego Rocha\n"
                        "Eduarda Lima\nFelipe Alves\nGabriela Costa\nHenrique Dias"
                    ),
                    "topicsText": "Ética em Algoritmos\nPrivacidade de Dados",
                    "allowRepeatTopics": True,
                    "sizeMode": "custom",
                    "groupSize": 4,
                    "remainderRule": "distribute",
                    "customSizes": "4, 4",
                    "groups": [],
                    "unassigned": []
                }
            ]
        }

    def load_state(self):
        try:
            if os.path.exists(STORAGE_FILE):
                with open(STORAGE_FILE, "r", encoding="utf-8") as f:
                    parsed = json.load(f)
                    if parsed and isinstance(parsed.get("stages"), list) and len(parsed["stages"]) > 0:
                        return parsed
        except Exception:
            pass
        return self.create_default_state()

    def save_state(self):
        try:
            with open(STORAGE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def get_active_stage(self):
        for s in self.state["stages"]:
            if s["id"] == self.state["activeStageId"]:
                return s
        return self.state["stages"][0]

    # --- Utilitários ---
    def parse_pool(self, raw_text):
        if not raw_text:
            return []
        return [item.strip() for item in re.split(r"[\n,]+", raw_text) if item.strip()]

    def shuffle_list(self, items):
        arr = list(items)
        random.shuffle(arr)
        return arr

    # --- Construção da Interface ---
    def build_ui(self):
        # ================= CABEÇALHO =================
        header = tk.Frame(self.root, bg="#0f172a", height=58, highlightthickness=1, highlightbackground="#1e293b")
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)

        header_inner = tk.Frame(header, bg="#0f172a")
        header_inner.pack(fill=tk.BOTH, expand=True, padx=20)

        title_box = tk.Frame(header_inner, bg="#0f172a")
        title_box.pack(side=tk.LEFT, pady=8)

        tk.Label(
            title_box, text="👥 Sorteador de Grupos & Assuntos",
            font=("Segoe UI", 14, "bold"), bg="#0f172a", fg="#ffffff"
        ).pack(anchor="w")
        tk.Label(
            title_box, text="Etapas independentes • Edição direta • Salvo localmente",
            font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8"
        ).pack(anchor="w")

        header_btns = tk.Frame(header_inner, bg="#0f172a")
        header_btns.pack(side=tk.RIGHT, pady=12)

        self.btn_add_stage = tk.Button(
            header_btns, text="+ Nova Etapa", font=("Segoe UI", 9, "bold"),
            bg="#2563eb", fg="white", activebackground="#3b82f6", activeforeground="white",
            relief=tk.FLAT, padx=12, pady=5, cursor="hand2", command=self.add_stage
        )
        self.btn_add_stage.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_reset_all = tk.Button(
            header_btns, text="Resetar Tudo", font=("Segoe UI", 9, "bold"),
            bg="#1e293b", fg="#cbd5e1", activebackground="#7f1d1d", activeforeground="#fca5a5",
            relief=tk.FLAT, padx=12, pady=5, cursor="hand2", command=self.reset_all
        )
        self.btn_reset_all.pack(side=tk.LEFT)

        # ================= BARRA DE ABAS DAS ETAPAS =================
        nav_bar = tk.Frame(self.root, bg="#090f1d", height=44, highlightthickness=1, highlightbackground="#1e293b")
        nav_bar.pack(fill=tk.X, side=tk.TOP)
        nav_bar.pack_propagate(False)

        self.tabs_container = tk.Frame(nav_bar, bg="#090f1d")
        self.tabs_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=6)

        # ================= RODAPÉ PROTEGIDO (CHANFRADO) =================
        self.footer = tk.Frame(
            self.root, bg="#0f172a", height=36,
            highlightthickness=1, highlightbackground="#1e293b"
        )
        self.footer.pack(fill=tk.X, side=tk.BOTTOM)
        self.footer.pack_propagate(False)

        footer_inner = tk.Frame(self.footer, bg="#0f172a")
        footer_inner.pack(expand=True)

        self.footer_prefix_lbl = tk.Label(
            footer_inner, text=self._brand_text,
            font=("Segoe UI", 9), bg="#0f172a", fg="#94a3b8"
        )
        self.footer_prefix_lbl.pack(side=tk.LEFT)

        self.footer_link_lbl = tk.Label(
            footer_inner, text=self._brand_url,
            font=("Segoe UI", 9, "bold"), bg="#0f172a", fg="#3b82f6", cursor="hand2"
        )
        self.footer_link_lbl.pack(side=tk.LEFT)
        self.footer_link_lbl.bind("<Button-1>", lambda e: webbrowser.open_new(self._brand_url))
        self.footer_link_lbl.bind("<Enter>", lambda e: self.footer_link_lbl.configure(fg="#60a5fa", underline=True))
        self.footer_link_lbl.bind("<Leave>", lambda e: self.footer_link_lbl.configure(fg="#3b82f6", underline=False))

        # ================= ÁREA PRINCIPAL (2 COLUNAS) =================
        main_area = tk.Frame(self.root, bg="#020617")
        main_area.pack(fill=tk.BOTH, expand=True, padx=18, pady=14)
        main_area.columnconfigure(0, weight=5, minsize=380)
        main_area.columnconfigure(1, weight=7)
        main_area.rowconfigure(0, weight=1)

        # ---------------- COLUNA ESQUERDA: CONFIGURAÇÕES ----------------
        left_panel = tk.Frame(main_area, bg="#0f172a", padx=16, pady=16, highlightthickness=1, highlightbackground="#1e293b")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Nome da Etapa + Excluir Etapa
        stage_top = tk.Frame(left_panel, bg="#0f172a")
        stage_top.pack(fill=tk.X, pady=(0, 10))

        name_col = tk.Frame(stage_top, bg="#0f172a")
        name_col.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))

        tk.Label(
            name_col, text="NOME DA ETAPA ATUAL", font=("Segoe UI", 8, "bold"),
            bg="#0f172a", fg="#94a3b8"
        ).pack(anchor="w")

        self.stage_name_var = tk.StringVar()
        self.stage_name_var.trace_add("write", self.on_stage_name_change)
        self.entry_stage_name = tk.Entry(
            name_col, textvariable=self.stage_name_var, font=("Segoe UI", 10, "bold"),
            bg="#020617", fg="#ffffff", insertbackground="white",
            relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155"
        )
        self.entry_stage_name.pack(fill=tk.X, ipady=4, pady=(2, 0))

        self.btn_delete_stage = tk.Button(
            stage_top, text="🗑 Excluir", font=("Segoe UI", 8, "bold"),
            bg="#020617", fg="#94a3b8", activebackground="#7f1d1d", activeforeground="#fca5a5",
            relief=tk.FLAT, padx=8, pady=5, cursor="hand2", command=self.delete_current_stage
        )
        self.btn_delete_stage.pack(side=tk.RIGHT, anchor="s")

        tk.Frame(left_panel, bg="#1e293b", height=1).pack(fill=tk.X, pady=(0, 10))

        # 1. Pool de Alunos
        stu_header = tk.Frame(left_panel, bg="#0f172a")
        stu_header.pack(fill=tk.X, pady=(0, 4))

        self.lbl_students_count = tk.Label(
            stu_header, text="1. Pool de Alunos (0)", font=("Segoe UI", 10, "bold"),
            bg="#0f172a", fg="#e2e8f0"
        )
        self.lbl_students_count.pack(side=tk.LEFT)

        self.btn_import_stage = tk.Button(
            stu_header, text="Importar de outra etapa", font=("Segoe UI", 8, "bold"),
            bg="#0f172a", fg="#60a5fa", activebackground="#0f172a", activeforeground="#93c5fd",
            relief=tk.FLAT, cursor="hand2", command=self.open_import_modal
        )
        self.btn_import_stage.pack(side=tk.RIGHT)

        self.txt_students = tk.Text(
            left_panel, height=5, font=("Segoe UI", 9), bg="#020617", fg="#f1f5f9",
            insertbackground="white", relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155",
            padx=8, pady=6
        )
        self.txt_students.pack(fill=tk.X, pady=(0, 10))
        self.txt_students.bind("<KeyRelease>", self.on_students_text_change)

        # 2. Pool de Assuntos / Temas
        top_header = tk.Frame(left_panel, bg="#0f172a")
        top_header.pack(fill=tk.X, pady=(0, 4))

        self.lbl_topics_count = tk.Label(
            top_header, text="2. Pool de Assuntos / Temas (0)", font=("Segoe UI", 10, "bold"),
            bg="#0f172a", fg="#e2e8f0"
        )
        self.lbl_topics_count.pack(side=tk.LEFT)

        self.repeat_topics_var = tk.BooleanVar(value=False)
        self.chk_repeat_topics = tk.Checkbutton(
            top_header, text="Permitir repetir tema", variable=self.repeat_topics_var,
            font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8", selectcolor="#020617",
            activebackground="#0f172a", activeforeground="#e2e8f0", cursor="hand2",
            command=self.on_repeat_topics_change
        )
        self.chk_repeat_topics.pack(side=tk.RIGHT)

        self.txt_topics = tk.Text(
            left_panel, height=4, font=("Segoe UI", 9), bg="#020617", fg="#f1f5f9",
            insertbackground="white", relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155",
            padx=8, pady=6
        )
        self.txt_topics.pack(fill=tk.X, pady=(0, 10))
        self.txt_topics.bind("<KeyRelease>", self.on_topics_text_change)

        tk.Frame(left_panel, bg="#1e293b", height=1).pack(fill=tk.X, pady=(0, 10))

        # 3. Tamanho dos Grupos
        tk.Label(
            left_panel, text="3. Tamanho dos Grupos", font=("Segoe UI", 10, "bold"),
            bg="#0f172a", fg="#e2e8f0"
        ).pack(anchor="w", pady=(0, 6))

        mode_bar = tk.Frame(left_panel, bg="#020617", padx=3, pady=3, highlightthickness=1, highlightbackground="#1e293b")
        mode_bar.pack(fill=tk.X, pady=(0, 8))
        mode_bar.columnconfigure(0, weight=1)
        mode_bar.columnconfigure(1, weight=1)

        self.btn_mode_fixed = tk.Button(
            mode_bar, text="Padrão (Alunos/Grupo)", font=("Segoe UI", 8, "bold"),
            bg="#2563eb", fg="white", relief=tk.FLAT, pady=5, cursor="hand2",
            command=lambda: self.set_size_mode("fixed")
        )
        self.btn_mode_fixed.grid(row=0, column=0, sticky="ew", padx=(0, 2))

        self.btn_mode_custom = tk.Button(
            mode_bar, text="Vagas por Grupo", font=("Segoe UI", 8, "bold"),
            bg="#020617", fg="#94a3b8", relief=tk.FLAT, pady=5, cursor="hand2",
            command=lambda: self.set_size_mode("custom")
        )
        self.btn_mode_custom.grid(row=0, column=1, sticky="ew", padx=(2, 0))

        self.mode_container = tk.Frame(left_panel, bg="#0f172a")
        self.mode_container.pack(fill=tk.X, pady=(0, 10))

        # Painel Modo Fixo
        self.panel_fixed = tk.Frame(self.mode_container, bg="#0f172a")
        self.panel_fixed.columnconfigure(0, weight=1)
        self.panel_fixed.columnconfigure(1, weight=1)

        col_sz = tk.Frame(self.panel_fixed, bg="#0f172a")
        col_sz.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        tk.Label(col_sz, text="Alunos por grupo:", font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8").pack(anchor="w")
        self.group_size_var = tk.StringVar(value="4")
        self.group_size_var.trace_add("write", self.on_fixed_settings_change)
        self.entry_group_size = tk.Entry(
            col_sz, textvariable=self.group_size_var, font=("Segoe UI", 10, "bold"),
            bg="#020617", fg="white", insertbackground="white",
            relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155"
        )
        self.entry_group_size.pack(fill=tk.X, ipady=4, pady=(2, 0))

        col_rem = tk.Frame(self.panel_fixed, bg="#0f172a")
        col_rem.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        tk.Label(col_rem, text="Se sobrar aluno:", font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8").pack(anchor="w")
        self.remainder_var = tk.StringVar(value="Distribuir nos grupos")
        self.combo_remainder = ttk.Combobox(
            col_rem, textvariable=self.remainder_var, state="readonly",
            values=["Distribuir nos grupos", "Criar grupo menor"], font=("Segoe UI", 9)
        )
        self.combo_remainder.pack(fill=tk.X, ipady=3, pady=(2, 0))
        self.combo_remainder.bind("<<ComboboxSelected>>", self.on_fixed_settings_change)

        # Painel Modo Personalizado
        self.panel_custom = tk.Frame(self.mode_container, bg="#0f172a")
        tk.Label(
            self.panel_custom, text="Quantidade de alunos por grupo (separados por vírgula):",
            font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8"
        ).pack(anchor="w")
        self.custom_sizes_var = tk.StringVar(value="4, 4, 3")
        self.custom_sizes_var.trace_add("write", self.on_custom_sizes_change)
        self.entry_custom_sizes = tk.Entry(
            self.panel_custom, textvariable=self.custom_sizes_var, font=("Segoe UI", 10, "bold"),
            bg="#020617", fg="white", insertbackground="white",
            relief=tk.FLAT, highlightthickness=1, highlightbackground="#334155"
        )
        self.entry_custom_sizes.pack(fill=tk.X, ipady=4, pady=(2, 0))

        # Feedback inline
        self.lbl_feedback = tk.Label(
            left_panel, text="", font=("Segoe UI", 8, "bold"),
            bg="#451a03", fg="#fcd34d", pady=5, padx=8, wraplength=340, justify=tk.LEFT
        )

        # Botão Principal Sortear Etapa
        self.btn_draw_stage = tk.Button(
            left_panel, text="SORTEAR ESTA ETAPA", font=("Segoe UI", 12, "bold"),
            bg="#059669", fg="white", activebackground="#10b981", activeforeground="white",
            relief=tk.FLAT, pady=10, cursor="hand2", command=self.draw_current_stage
        )
        self.btn_draw_stage.pack(fill=tk.X, side=tk.BOTTOM)

        # ---------------- COLUNA DIREITA: GRUPOS SORTEADOS ----------------
        right_panel = tk.Frame(main_area, bg="#020617")
        right_panel.grid(row=0, column=1, sticky="nsew")

        # Barra superior dos resultados
        res_toolbar = tk.Frame(right_panel, bg="#0f172a", padx=14, pady=10, highlightthickness=1, highlightbackground="#1e293b")
        res_toolbar.pack(fill=tk.X, pady=(0, 10))

        res_title_box = tk.Frame(res_toolbar, bg="#0f172a")
        res_title_box.pack(side=tk.LEFT)

        self.lbl_results_title = tk.Label(
            res_title_box, text="Grupos Sorteados", font=("Segoe UI", 11, "bold"),
            bg="#0f172a", fg="#ffffff"
        )
        self.lbl_results_title.pack(anchor="w")

        tk.Label(
            res_title_box, text="Clique em qualquer nome, grupo ou assunto para editar.",
            font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8"
        ).pack(anchor="w")

        res_actions = tk.Frame(res_toolbar, bg="#0f172a")
        res_actions.pack(side=tk.RIGHT)

        tk.Button(
            res_actions, text="+ Grupo Manual", font=("Segoe UI", 8, "bold"),
            bg="#1e293b", fg="#e2e8f0", activebackground="#334155", activeforeground="white",
            relief=tk.FLAT, padx=10, pady=5, cursor="hand2", command=self.add_empty_group
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            res_actions, text="Resortear Assuntos", font=("Segoe UI", 8, "bold"),
            bg="#1e293b", fg="#34d399", activebackground="#334155", activeforeground="#6ee7b7",
            relief=tk.FLAT, padx=10, pady=5, cursor="hand2", command=self.reshuffle_topics_only
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            res_actions, text="Copiar Texto", font=("Segoe UI", 8, "bold"),
            bg="#172554", fg="#60a5fa", activebackground="#1e3a8a", activeforeground="white",
            relief=tk.FLAT, padx=10, pady=5, cursor="hand2", command=self.copy_results_to_clipboard
        ).pack(side=tk.LEFT)

        # Barra de Alunos Não Alocados (oculta por padrão)
        self.unassigned_frame = tk.Frame(right_panel, bg="#0f172a", padx=12, pady=8, highlightthickness=1, highlightbackground="#92400e")
        self.lbl_unassigned = tk.Label(
            self.unassigned_frame, text="Alunos fora da capacidade definida (0):",
            font=("Segoe UI", 8, "bold"), bg="#0f172a", fg="#fbbf24"
        )
        self.lbl_unassigned.pack(anchor="w", pady=(0, 4))
        self.unassigned_chips_frame = tk.Frame(self.unassigned_frame, bg="#0f172a")
        self.unassigned_chips_frame.pack(fill=tk.X)

        # Área rolável para os cartões de grupos
        scroll_wrapper = tk.Frame(right_panel, bg="#020617")
        scroll_wrapper.pack(fill=tk.BOTH, expand=True)

        self.groups_canvas = tk.Canvas(scroll_wrapper, bg="#020617", highlightthickness=0)
        self.groups_scrollbar = ttk.Scrollbar(scroll_wrapper, orient=tk.VERTICAL, command=self.groups_canvas.yview)
        self.groups_inner = tk.Frame(self.groups_canvas, bg="#020617")

        self.groups_inner.bind(
            "<Configure>",
            lambda e: self.groups_canvas.configure(scrollregion=self.groups_canvas.bbox("all"))
        )
        self.canvas_window = self.groups_canvas.create_window((0, 0), window=self.groups_inner, anchor="nw")
        self.groups_canvas.configure(yscrollcommand=self.groups_scrollbar.set)
        self.groups_canvas.bind("<Configure>", self._on_canvas_resize)

        # Suporte a rolagem com a roda do mouse
        self.groups_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.groups_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.groups_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _on_canvas_resize(self, event):
        self.groups_canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        if self.groups_canvas.winfo_exists():
            self.groups_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # --- Guarda de Integridade e Proteção de Propriedade ---
    def _verify_integrity(self):
        try:
            current_txt = self.footer_prefix_lbl.cget("text")
            current_url = self.footer_link_lbl.cget("text")
            current_digest = hashlib.sha256(
                (current_txt + current_url).encode("utf-8")
            ).hexdigest()

            footer_visible = self.footer.winfo_ismapped() and self.footer_link_lbl.winfo_ismapped()
            official_digest = "e69205d76b3fbff94e7634b2bb873943c32e6be732445bd82c7d1dc2b54d8a14"

            if (
                current_digest != official_digest
                or self._expected_digest != official_digest
                or not footer_visible
            ):
                self._trigger_ownership_lock()
                return False
            return True
        except Exception:
            self._trigger_ownership_lock()
            return False

    def _trigger_ownership_lock(self):
        if self._tampered:
            return
        self._tampered = True
        self.btn_draw_stage.configure(
            state=tk.DISABLED,
            text="BLOQUEADO - PROPRIEDADE PROTEGIDA",
            bg="#7f1d1d",
            disabledforeground="#fca5a5"
        )
        self.show_feedback("AVISO DE PROPRIEDADE: Créditos originais de R.S.R alterados ou removidos.", is_error=True)
        messagebox.showwarning(
            "Aviso de Propriedade Intelectual",
            "A marca ou mensagem de utilização original de R.S.R foi alterada ou removida.\n\n"
            "Repositório oficial: https://github.com/profgeografo1\n\n"
            "Restaure o rodapé original para desbloquear a aplicação."
        )

    def _start_integrity_watchdog(self):
        self._verify_integrity()
        if not self._tampered:
            self.root.after(2000, self._start_integrity_watchdog)

    # --- Feedback Inline ---
    def show_feedback(self, msg, is_error=False):
        if not msg:
            self.lbl_feedback.pack_forget()
        else:
            self.lbl_feedback.configure(
                text=msg,
                bg="#7f1d1d" if is_error else "#451a03",
                fg="#fca5a5" if is_error else "#fcd34d"
            )
            self.lbl_feedback.pack(fill=tk.X, pady=(0, 8), before=self.btn_draw_stage)

    # --- Gerenciamento de Etapas ---
    def add_stage(self):
        if not self._verify_integrity():
            return
        idx = len(self.state["stages"]) + 1
        new_id = f"stage-{random.randint(10000, 99999)}"
        current = self.get_active_stage()
        self.state["stages"].append({
            "id": new_id,
            "name": f"Etapa {idx}",
            "studentsText": current.get("studentsText", ""),
            "topicsText": "",
            "allowRepeatTopics": False,
            "sizeMode": "fixed",
            "groupSize": 4,
            "remainderRule": "distribute",
            "customSizes": "4, 4",
            "groups": [],
            "unassigned": []
        })
        self.state["activeStageId"] = new_id
        self.show_feedback("")
        self.render_all()

    def delete_current_stage(self):
        if len(self.state["stages"]) <= 1:
            return
        stage = self.get_active_stage()
        if messagebox.askyesno("Excluir Etapa", f"Deseja excluir '{stage['name']}'?"):
            self.state["stages"] = [s for s in self.state["stages"] if s["id"] != stage["id"]]
            self.state["activeStageId"] = self.state["stages"][0]["id"]
            self.show_feedback("")
            self.render_all()

    def reset_all(self):
        if messagebox.askyesno("Resetar Tudo", "Restaurar todas as etapas e dados de exemplo originais?"):
            self.state = self.create_default_state()
            self.show_feedback("Dados padrão restaurados.")
            self.render_all()

    def open_import_modal(self):
        other_stages = [s for s in self.state["stages"] if s["id"] != self.state["activeStageId"]]
        if not other_stages:
            return

        modal = tk.Toplevel(self.root)
        modal.title("Importar de Outra Etapa")
        modal.configure(bg="#0f172a")
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        w, h = 400, 200
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (w // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (h // 2)
        modal.geometry(f"{w}x{h}+{x}+{y}")

        box = tk.Frame(modal, bg="#0f172a", padx=20, pady=20)
        box.pack(fill=tk.BOTH, expand=True)

        tk.Label(box, text="Importar Alunos e Assuntos", font=("Segoe UI", 11, "bold"), bg="#0f172a", fg="white").pack(anchor="w")
        tk.Label(box, text="Copia as listas sem alterar os grupos da etapa de origem.", font=("Segoe UI", 8), bg="#0f172a", fg="#94a3b8").pack(anchor="w", pady=(2, 10))

        names = [s["name"] for s in other_stages]
        sel_var = tk.StringVar(value=names[0])
        combo = ttk.Combobox(box, textvariable=sel_var, values=names, state="readonly", font=("Segoe UI", 9))
        combo.pack(fill=tk.X, pady=(0, 14))

        btns = tk.Frame(box, bg="#0f172a")
        btns.pack(fill=tk.X)

        def confirm():
            chosen_idx = combo.current()
            if 0 <= chosen_idx < len(other_stages):
                src = other_stages[chosen_idx]
                dst = self.get_active_stage()
                dst["studentsText"] = src["studentsText"]
                dst["topicsText"] = src["topicsText"]
                self.show_feedback(f"Dados importados de '{src['name']}'.")
                self.render_all()
            modal.destroy()

        tk.Button(btns, text="Importar Dados", font=("Segoe UI", 9, "bold"), bg="#2563eb", fg="white", relief=tk.FLAT, padx=12, pady=5, cursor="hand2", command=confirm).pack(side=tk.RIGHT)
        tk.Button(btns, text="Cancelar", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#cbd5e1", relief=tk.FLAT, padx=12, pady=5, cursor="hand2", command=modal.destroy).pack(side=tk.RIGHT, padx=(0, 8))

    # --- Eventos dos Campos de Configuração ---
    def on_stage_name_change(self, *args):
        if self._updating_ui:
            return
        stage = self.get_active_stage()
        stage["name"] = self.stage_name_var.get().strip() or "Etapa sem nome"
        self.lbl_results_title.configure(text=f"Grupos — {stage['name']}")
        self.render_tabs()
        self.save_state()

    def on_students_text_change(self, event=None):
        if self._updating_ui:
            return
        stage = self.get_active_stage()
        stage["studentsText"] = self.txt_students.get("1.0", tk.END).rstrip("\n")
        self.lbl_students_count.configure(text=f"1. Pool de Alunos ({len(self.parse_pool(stage['studentsText']))})")
        self.save_state()

    def on_topics_text_change(self, event=None):
        if self._updating_ui:
            return
        stage = self.get_active_stage()
        stage["topicsText"] = self.txt_topics.get("1.0", tk.END).rstrip("\n")
        self.lbl_topics_count.configure(text=f"2. Pool de Assuntos / Temas ({len(self.parse_pool(stage['topicsText']))})")
        self.save_state()

    def on_repeat_topics_change(self):
        if self._updating_ui:
            return
        stage = self.get_active_stage()
        stage["allowRepeatTopics"] = self.repeat_topics_var.get()
        self.save_state()

    def set_size_mode(self, mode):
        stage = self.get_active_stage()
        stage["sizeMode"] = mode
        self.render_stage_editor()
        self.save_state()

    def on_fixed_settings_change(self, *args):
        if self._updating_ui:
            return
        stage = self.get_active_stage()
        try:
            val = int(self.group_size_var.get())
            if val >= 1:
                stage["groupSize"] = val
        except ValueError:
            pass
        stage["remainderRule"] = "separate" if self.remainder_var.get() == "Criar grupo menor" else "distribute"
        self.save_state()

    def on_custom_sizes_change(self, *args):
        if self._updating_ui:
            return
        stage = self.get_active_stage()
        stage["customSizes"] = self.custom_sizes_var.get()
        self.save_state()

    # --- Lógica de Sorteio da Etapa ---
    def draw_current_stage(self):
        if not self._verify_integrity():
            return

        stage = self.get_active_stage()
        students = self.parse_pool(stage["studentsText"])
        topics = self.parse_pool(stage["topicsText"])

        if not students:
            self.show_feedback("Adicione pelo menos 1 aluno no Pool de Alunos antes de sortear.", is_error=True)
            return

        shuffled_students = self.shuffle_list(students)
        new_groups = []
        unassigned = []

        if stage["sizeMode"] == "custom":
            sizes = []
            for part in stage["customSizes"].split(","):
                part = part.strip()
                if part.isdigit() and int(part) > 0:
                    sizes.append(int(part))

            if not sizes:
                self.show_feedback("Informe quantidades válidas separadas por vírgula (ex: 3, 4, 4).", is_error=True)
                return

            cursor = 0
            for idx, cap in enumerate(sizes):
                members = shuffled_students[cursor:cursor + cap]
                cursor += cap
                new_groups.append({
                    "name": f"Grupo {idx + 1}",
                    "topic": "",
                    "members": members
                })
            unassigned = shuffled_students[cursor:]
        else:
            size = max(1, int(stage.get("groupSize", 4)))
            total = len(shuffled_students)
            num_full = total // size
            remainder = total % size

            if num_full == 0:
                new_groups.append({
                    "name": "Grupo 1",
                    "topic": "",
                    "members": shuffled_students
                })
            else:
                cursor = 0
                for idx in range(num_full):
                    new_groups.append({
                        "name": f"Grupo {idx + 1}",
                        "topic": "",
                        "members": shuffled_students[cursor:cursor + size]
                    })
                    cursor += size

                rem_students = shuffled_students[cursor:]
                if rem_students:
                    if stage.get("remainderRule") == "separate":
                        new_groups.append({
                            "name": f"Grupo {len(new_groups) + 1}",
                            "topic": "",
                            "members": rem_students
                        })
                    else:
                        for idx, stu in enumerate(rem_students):
                            new_groups[idx % len(new_groups)]["members"].append(stu)

        # Atribuição de Assuntos / Temas
        self._assign_topics_to_groups(new_groups, topics, stage.get("allowRepeatTopics", False))

        stage["groups"] = new_groups
        stage["unassigned"] = unassigned

        if topics and not stage.get("allowRepeatTopics", False) and len(topics) < len(new_groups):
            self.show_feedback(
                f"Aviso: Há {len(new_groups)} grupos, mas apenas {len(topics)} temas únicos. Alguns grupos ficaram sem tema."
            )
        else:
            self.show_feedback("")

        self.render_all()

    def _assign_topics_to_groups(self, groups, topics, allow_repeat):
        if not topics or not groups:
            for g in groups:
                g["topic"] = ""
            return

        if allow_repeat:
            pool = []
            while len(pool) < len(groups):
                pool.extend(self.shuffle_list(topics))
            for idx, g in enumerate(groups):
                g["topic"] = pool[idx]
        else:
            shuffled_topics = self.shuffle_list(topics)
            for idx, g in enumerate(groups):
                g["topic"] = shuffled_topics[idx] if idx < len(shuffled_topics) else ""

    def reshuffle_topics_only(self):
        if not self._verify_integrity():
            return
        stage = self.get_active_stage()
        if not stage["groups"]:
            return
        topics = self.parse_pool(stage["topicsText"])
        if not topics:
            self.show_feedback("Nenhum assunto cadastrado no Pool de Assuntos para sortear.", is_error=True)
            return
        self._assign_topics_to_groups(stage["groups"], topics, stage.get("allowRepeatTopics", False))
        self.show_feedback("Assuntos resorteados mantendo os integrantes.")
        self.render_all()

    # --- Manipulação Manual dos Grupos ---
    def add_empty_group(self):
        if not self._verify_integrity():
            return
        stage = self.get_active_stage()
        stage["groups"].append({
            "name": f"Grupo {len(stage['groups']) + 1}",
            "topic": "",
            "members": []
        })
        self.render_all()

    def delete_group(self, g_idx):
        stage = self.get_active_stage()
        if 0 <= g_idx < len(stage["groups"]):
            stage["groups"].pop(g_idx)
            self.render_all()

    def edit_group_name(self, g_idx):
        stage = self.get_active_stage()
        current_name = stage["groups"][g_idx]["name"]
        new_name = simpledialog.askstring("Editar Grupo", "Novo nome do grupo:", initialvalue=current_name, parent=self.root)
        if new_name and new_name.strip():
            stage["groups"][g_idx]["name"] = new_name.strip()
            self.render_all()

    def edit_group_topic(self, g_idx):
        stage = self.get_active_stage()
        current_topic = stage["groups"][g_idx]["topic"]
        new_topic = simpledialog.askstring("Editar Assunto", "Assunto / Tema do grupo:", initialvalue=current_topic, parent=self.root)
        if new_topic is not None:
            stage["groups"][g_idx]["topic"] = new_topic.strip()
            self.render_all()

    def add_member_to_group(self, g_idx):
        stage = self.get_active_stage()
        new_member = simpledialog.askstring("Adicionar Integrante", "Nome do aluno:", parent=self.root)
        if new_member and new_member.strip():
            stage["groups"][g_idx]["members"].append(new_member.strip())
            self.render_all()

    def edit_member(self, g_idx, m_idx):
        stage = self.get_active_stage()
        current_val = stage["groups"][g_idx]["members"][m_idx]
        new_val = simpledialog.askstring("Editar Integrante", "Nome do aluno:", initialvalue=current_val, parent=self.root)
        if new_val and new_val.strip():
            stage["groups"][g_idx]["members"][m_idx] = new_val.strip()
            self.render_all()

    def remove_member(self, g_idx, m_idx):
        stage = self.get_active_stage()
        if 0 <= g_idx < len(stage["groups"]) and 0 <= m_idx < len(stage["groups"][g_idx]["members"]):
            stage["groups"][g_idx]["members"].pop(m_idx)
            self.render_all()

    def assign_unassigned_student(self, u_idx):
        stage = self.get_active_stage()
        if 0 <= u_idx < len(stage["unassigned"]):
            if not stage["groups"]:
                stage["groups"].append({"name": "Grupo 1", "topic": "", "members": []})
            student = stage["unassigned"].pop(u_idx)
            stage["groups"][-1]["members"].append(student)
            self.render_all()

    def copy_results_to_clipboard(self):
        stage = self.get_active_stage()
        if not stage["groups"]:
            self.show_feedback("Nenhum grupo sorteado para copiar.", is_error=True)
            return

        lines = [f"=== {stage['name'].upper()} ===", ""]
        for g in stage["groups"]:
            lines.append(f"• {g['name']} ({len(g['members'])} alunos)")
            if g["topic"]:
                lines.append(f"  Assunto: {g['topic']}")
            for m in g["members"]:
                lines.append(f"  - {m}")
            lines.append("")

        text = "\n".join(lines).strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.show_feedback("Resultado formatado copiado para a área de transferência!")

    # --- Renderização da Interface ---
    def render_all(self):
        self.render_tabs()
        self.render_stage_editor()
        self.render_groups()
        self.save_state()

    def render_tabs(self):
        for widget in self.tabs_container.winfo_children():
            widget.destroy()

        for stage in self.state["stages"]:
            is_active = stage["id"] == self.state["activeStageId"]
            g_count = len(stage.get("groups", []))
            label = f"{stage['name']} ({g_count}g)" if g_count > 0 else stage["name"]

            btn = tk.Button(
                self.tabs_container,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg="#2563eb" if is_active else "#0f172a",
                fg="#ffffff" if is_active else "#94a3b8",
                activebackground="#1d4ed8" if is_active else "#1e293b",
                activeforeground="#ffffff",
                relief=tk.FLAT,
                padx=12,
                pady=3,
                cursor="hand2",
                command=lambda sid=stage["id"]: self._select_stage(sid)
            )
            btn.pack(side=tk.LEFT, padx=(0, 6))

        if len(self.state["stages"]) > 1:
            self.btn_import_stage.pack(side=tk.RIGHT)
            self.btn_delete_stage.configure(state=tk.NORMAL)
        else:
            self.btn_import_stage.pack_forget()
            self.btn_delete_stage.configure(state=tk.DISABLED)

    def _select_stage(self, stage_id):
        self.state["activeStageId"] = stage_id
        self.show_feedback("")
        self.render_all()

    def render_stage_editor(self):
        self._updating_ui = True
        try:
            stage = self.get_active_stage()
            self.stage_name_var.set(stage["name"])

            self.txt_students.delete("1.0", tk.END)
            self.txt_students.insert("1.0", stage["studentsText"])
            self.lbl_students_count.configure(text=f"1. Pool de Alunos ({len(self.parse_pool(stage['studentsText']))})")

            self.txt_topics.delete("1.0", tk.END)
            self.txt_topics.insert("1.0", stage["topicsText"])
            self.lbl_topics_count.configure(text=f"2. Pool de Assuntos / Temas ({len(self.parse_pool(stage['topicsText']))})")

            self.repeat_topics_var.set(bool(stage.get("allowRepeatTopics", False)))
            self.group_size_var.set(str(stage.get("groupSize", 4)))
            self.remainder_var.set(
                "Criar grupo menor" if stage.get("remainderRule") == "separate" else "Distribuir nos grupos"
            )
            self.custom_sizes_var.set(stage.get("customSizes", "4, 4"))

            if stage.get("sizeMode") == "custom":
                self.btn_mode_custom.configure(bg="#2563eb", fg="white")
                self.btn_mode_fixed.configure(bg="#020617", fg="#94a3b8")
                self.panel_fixed.pack_forget()
                self.panel_custom.pack(fill=tk.X)
            else:
                self.btn_mode_fixed.configure(bg="#2563eb", fg="white")
                self.btn_mode_custom.configure(bg="#020617", fg="#94a3b8")
                self.panel_custom.pack_forget()
                self.panel_fixed.pack(fill=tk.X)

            self.lbl_results_title.configure(text=f"Grupos — {stage['name']}")
        finally:
            self._updating_ui = False

    def render_groups(self):
        stage = self.get_active_stage()

        # Alunos não alocados
        for w in self.unassigned_chips_frame.winfo_children():
            w.destroy()

        unassigned = stage.get("unassigned", [])
        if unassigned:
            self.lbl_unassigned.configure(text=f"Alunos fora da capacidade definida ({len(unassigned)}):")
            for idx, student in enumerate(unassigned):
                chip = tk.Button(
                    self.unassigned_chips_frame,
                    text=f"{student}  [+]",
                    font=("Segoe UI", 8, "bold"),
                    bg="#020617",
                    fg="#fcd34d",
                    activebackground="#1e293b",
                    activeforeground="#ffffff",
                    relief=tk.FLAT,
                    padx=8,
                    pady=3,
                    cursor="hand2",
                    command=lambda i=idx: self.assign_unassigned_student(i)
                )
                chip.pack(side=tk.LEFT, padx=(0, 6), pady=2)
            self.unassigned_frame.pack(fill=tk.X, pady=(0, 10), before=self.groups_canvas.master)
        else:
            self.unassigned_frame.pack_forget()

        # Limpa grade de cartões
        for w in self.groups_inner.winfo_children():
            w.destroy()

        groups = stage.get("groups", [])
        if not groups:
            empty_box = tk.Frame(
                self.groups_inner, bg="#090f1d", pady=45, padx=20,
                highlightthickness=1, highlightbackground="#1e293b"
            )
            empty_box.pack(fill=tk.X, pady=10)
            tk.Label(
                empty_box, text="Nenhum grupo sorteado nesta etapa ainda.",
                font=("Segoe UI", 10, "bold"), bg="#090f1d", fg="#94a3b8"
            ).pack()
            tk.Label(
                empty_box,
                text="Configure os pools ao lado e clique em SORTEAR ESTA ETAPA.",
                font=("Segoe UI", 8), bg="#090f1d", fg="#64748b"
            ).pack(pady=(4, 0))
            return

        # Grade em 2 colunas
        self.groups_inner.columnconfigure(0, weight=1, uniform="grp_col")
        self.groups_inner.columnconfigure(1, weight=1, uniform="grp_col")

        for g_idx, group in enumerate(groups):
            row = g_idx // 2
            col = g_idx % 2

            card = tk.Frame(
                self.groups_inner, bg="#0f172a", padx=14, pady=12,
                highlightthickness=1, highlightbackground="#1e293b"
            )
            card.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

            # Cabeçalho do cartão
            card_top = tk.Frame(card, bg="#0f172a")
            card_top.pack(fill=tk.X, pady=(0, 8))

            name_lbl = tk.Label(
                card_top, text=group["name"], font=("Segoe UI", 11, "bold"),
                bg="#0f172a", fg="#ffffff", cursor="hand2"
            )
            name_lbl.pack(side=tk.LEFT)
            name_lbl.bind("<Button-1>", lambda e, idx=g_idx: self.edit_group_name(idx))

            count_badge = tk.Label(
                card_top,
                text=f"{len(group['members'])} {'aluno' if len(group['members']) == 1 else 'alunos'}",
                font=("Segoe UI", 8, "bold"), bg="#1e293b", fg="#cbd5e1", padx=7, pady=1
            )
            count_badge.pack(side=tk.LEFT, padx=(8, 0))

            tk.Button(
                card_top, text="Excluir", font=("Segoe UI", 8, "bold"),
                bg="#0f172a", fg="#64748b", activebackground="#0f172a", activeforeground="#f87171",
                relief=tk.FLAT, cursor="hand2", command=lambda idx=g_idx: self.delete_group(idx)
            ).pack(side=tk.RIGHT)

            # Bloco de Assunto / Tema
            topic_box = tk.Frame(card, bg="#020617", padx=8, pady=6, highlightthickness=1, highlightbackground="#1e293b")
            topic_box.pack(fill=tk.X, pady=(0, 8))

            tk.Label(
                topic_box, text="ASSUNTO / TEMA (clique para editar)",
                font=("Segoe UI", 7, "bold"), bg="#020617", fg="#64748b"
            ).pack(anchor="w")

            has_topic = bool(group.get("topic"))
            topic_lbl = tk.Label(
                topic_box,
                text=group["topic"] if has_topic else "Sem assunto definido",
                font=("Segoe UI", 9, "bold" if has_topic else "italic"),
                bg="#020617",
                fg="#34d399" if has_topic else "#64748b",
                wraplength=260,
                justify=tk.LEFT,
                cursor="hand2"
            )
            topic_lbl.pack(anchor="w", pady=(2, 0))
            topic_lbl.bind("<Button-1>", lambda e, idx=g_idx: self.edit_group_topic(idx))

            # Lista de Integrantes
            for m_idx, member in enumerate(group["members"]):
                row_m = tk.Frame(card, bg="#020617", padx=8, pady=4, highlightthickness=1, highlightbackground="#1e293b")
                row_m.pack(fill=tk.X, pady=2)

                m_lbl = tk.Label(
                    row_m, text=member, font=("Segoe UI", 9),
                    bg="#020617", fg="#e2e8f0", anchor="w", cursor="hand2"
                )
                m_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
                m_lbl.bind("<Button-1>", lambda e, gi=g_idx, mi=m_idx: self.edit_member(gi, mi))

                tk.Button(
                    row_m, text="✕", font=("Segoe UI", 8, "bold"),
                    bg="#020617", fg="#64748b", activebackground="#020617", activeforeground="#f87171",
                    relief=tk.FLAT, cursor="hand2", command=lambda gi=g_idx, mi=m_idx: self.remove_member(gi, mi)
                ).pack(side=tk.RIGHT)

            # Botão + Adicionar Integrante Manualmente
            tk.Button(
                card, text="+ Adicionar integrante", font=("Segoe UI", 8, "bold"),
                bg="#090f1d", fg="#94a3b8", activebackground="#1e293b", activeforeground="#ffffff",
                relief=tk.FLAT, pady=4, cursor="hand2",
                command=lambda idx=g_idx: self.add_member_to_group(idx)
            ).pack(fill=tk.X, pady=(6, 0))


if __name__ == "__main__":
    root = tk.Tk()
    app = SorteadorGruposApp(root)
    root.mainloop()
