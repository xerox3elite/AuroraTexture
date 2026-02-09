"""
AuroraTextures 0.1 alpha
Composants UI modernes : boutons arrondis, toggle switches
"""

import tkinter as tk
from tkinter import ttk

# --- Bouton moderne avec effet hover ---
class ModernButton(ttk.Button):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)

        # Style de base
        self.style = ttk.Style()
        self.style.configure("Modern.TButton",
                             padding=10,
                             relief="flat",
                             borderwidth=0,
                             background="#444",
                             foreground="white",
                             font=("Segoe UI", 12, "bold"))

        self.configure(style="Modern.TButton")

        # Effets hover
        self.bind("<Enter>", self.on_hover)
        self.bind("<Leave>", self.on_leave)

    def on_hover(self, event):
        self.style.configure("Modern.TButton",
                             padding=12,
                             background="#666")

    def on_leave(self, event):
        self.style.configure("Modern.TButton",
                             padding=10,
                             background="#444")

# --- Toggle switch moderne ---
class ToggleSwitch(tk.Frame):
    def __init__(self, master=None, command=None, initial=False):
        super().__init__(master)
        self.command = command
        self.var = tk.BooleanVar(value=initial)

        # Canvas pour dessiner le switch
        self.canvas = tk.Canvas(self, width=60, height=30,
                                bg=self.master.cget("bg"),
                                highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.toggle)

        self.draw()

    def draw(self):
        self.canvas.delete("all")
        if self.var.get():
            # ON
            self.canvas.create_rectangle(0, 0, 60, 30,
                                         fill="#4CAF50", outline="", width=0)
            self.canvas.create_oval(30, 0, 60, 30,
                                    fill="white", outline="")
        else:
            # OFF
            self.canvas.create_rectangle(0, 0, 60, 30,
                                         fill="#ccc", outline="", width=0)
            self.canvas.create_oval(0, 0, 30, 30,
                                    fill="white", outline="")

    def toggle(self, event=None):
        self.var.set(not self.var.get())
        self.draw()
        if self.command:
            self.command(self.var.get())