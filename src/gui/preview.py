"""
AuroraTextures 0.1 alpha
Gestion de la preview des textures (zoom, scroll, responsive)
"""

import tkinter as tk
from PIL import Image, ImageTk

class PreviewFrame(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master, bg="#222222")

        # Canvas avec scrollbars
        self.canvas = tk.Canvas(self, bg="#222222", highlightthickness=0)
        self.hbar = tk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.vbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=self.hbar.set, yscrollcommand=self.vbar.set)

        self.hbar.pack(side="bottom", fill="x")
        self.vbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Image affichée
        self.imgtk = None
        self.current_img = None
        self.zoom = 1.0

        # Bind pour zoom avec molette
        self.canvas.bind("<MouseWheel>", self.on_zoom)

    def show_image(self, img):
        """Afficher une image PIL dans la preview"""
        self.current_img = img
        self.update_preview()

    def update_preview(self):
        if self.current_img is None:
            return
        # Appliquer zoom
        w, h = self.current_img.size
        w = int(w * self.zoom)
        h = int(h * self.zoom)
        disp = self.current_img.resize((w, h))
        self.imgtk = ImageTk.PhotoImage(disp)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.imgtk)
        self.canvas.config(scrollregion=(0, 0, w, h))

    def on_zoom(self, event):
        """Zoom avec molette de la souris"""
        if event.delta > 0:
            self.zoom *= 1.1
        else:
            self.zoom /= 1.1
        if self.zoom < 0.2:
            self.zoom = 0.2
        if self.zoom > 5.0:
            self.zoom = 5.0
        self.update_preview()