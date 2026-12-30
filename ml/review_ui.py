"""Local desktop UI. No network, telemetry, exports or temporary preview files."""

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageDraw, ImageTk

from ml.review import DECISIONS, latest, pending, photograph, record, revision


class Reviewer:
    def __init__(self, window, db, alias, rows):
        self.window, self.db, self.alias, self.rows = window, db, alias, rows
        window.title("CivicSense AI  /  India road review")
        window.geometry(
            f"{min(1120, window.winfo_screenwidth() - 40)}x{min(815, window.winfo_screenheight() - 100)}"
        )
        window.minsize(780, 540)
        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(window, bg="#102537", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self.draw)
        self.canvas.bind("<Button-1>", self.zoom)
        panel = ttk.Frame(window, padding=14)
        panel.grid(row=0, column=1, sticky="ns")
        self.header = ttk.Label(panel, font=("Segoe UI", 12, "bold"))
        self.header.pack(anchor="w")
        self.progress = ttk.Progressbar(panel, length=295, maximum=len(rows))
        self.progress.pack(fill="x", pady=6)
        self.info = ttk.Label(panel, wraplength=300, justify="left")
        self.info.pack(anchor="w")
        self.choice = tk.StringVar(window)
        for name in DECISIONS:
            ttk.Radiobutton(panel, text=name, variable=self.choice, value=name).pack(
                anchor="w", pady=2
            )
        self.reveal_button = ttk.Button(
            panel, text="Compare with source boxes", command=self.reveal
        )
        self.reveal_button.pack(fill="x", pady=6)
        self.overlay = tk.BooleanVar(window)
        self.toggle = ttk.Checkbutton(
            panel,
            text="Show boxes · orange D40 / cyan other",
            variable=self.overlay,
            command=self.draw,
        )
        self.toggle.pack(anchor="w")
        ttk.Label(panel, text="Review note · omit personal details").pack(
            anchor="w", pady=(8, 2)
        )
        self.note = ttk.Entry(panel, width=42)
        self.note.pack(fill="x")
        self.save_button = ttk.Button(
            panel, text="Save decision and continue", command=self.save
        )
        self.save_button.pack(fill="x", pady=8)
        nav = ttk.Frame(panel)
        nav.pack(fill="x")
        for name, delta in [("Previous", -1), ("Next", 1), ("Resume", 0)]:
            ttk.Button(nav, text=name, command=lambda n=delta: self.move(n)).pack(
                side="left", expand=True, fill="x"
            )
        ttk.Label(
            panel,
            text="Click the road to zoom. Click again to reset.\nNo visible pothole can still mean cracked road.\nOnly Save records a decision.",
            foreground="#295d68",
        ).pack(anchor="w", pady=8)
        window.protocol("WM_DELETE_WINDOW", self.close)
        self.image = None
        self.done = latest(db, alias)
        self.load(pending(rows, self.done))

    def discard(self):
        return not (self.choice.get() or self.note.get()) or messagebox.askyesno(
            "Unsaved review", "Discard the unsaved selection?"
        )

    def close(self):
        if self.discard():
            self.window.destroy()

    def move(self, delta):
        if self.discard():
            self.done = latest(self.db, self.alias)
            self.load(
                (self.index + delta) % len(self.rows)
                if delta
                else pending(self.rows, self.done)
            )

    def load(self, index):
        self.index = 0 if index is None else index
        self.row = self.rows[self.index]
        self.expected = revision(self.db, self.alias, self.row)
        self.first = None
        self.focus = None
        self.choice.set("")
        self.overlay.set(False)
        self.note.delete(0, "end")
        self.toggle.configure(state="disabled")
        self.reveal_button.configure(state="normal")
        self.save_button.configure(state="disabled")
        self.progress["value"] = len(self.done)
        self.header.configure(
            text=f"{self.alias}  ·  {len(self.done)} / {len(self.rows)}"
        )
        self.info.configure(
            text=f"{self.row['split'].title()}  •  {self.index + 1}  •  {self.row['id']}\nInspect first. Select a provisional decision."
            + (
                "\nAlready saved. A new save appends a revision."
                if self.row["id"] in self.done
                else ""
            )
        )
        self.image = None
        self.canvas.delete("all")
        try:
            self.image = photograph(self.row)
        except (ValueError, OSError) as error:
            self.reveal_button.configure(state="disabled")
            messagebox.showerror("Integrity check failed", str(error))
            return
        self.draw()
        if index is None:
            messagebox.showinfo(
                "Queue complete",
                "All development images have decisions. Close to finish or navigate to revise.",
            )

    def reveal(self):
        if not self.choice.get():
            messagebox.showinfo(
                "First impression", "Choose one option before revealing annotations."
            )
            return
        self.first = self.choice.get()
        self.reveal_button.configure(state="disabled")
        self.overlay.set(True)
        self.toggle.configure(state="normal")
        self.save_button.configure(state="normal")
        count = sum(b[0] == "D40" for b in self.row["boxes"])
        self.info.configure(
            text=f"{self.row['id']}  •  {count} source D40 boxes\nCheck missed and incorrect markings.\nConfirm or change your decision."
        )
        self.draw()

    def save(self):
        if self.first is None:
            return
        try:
            record(
                self.db,
                self.alias,
                self.row,
                self.first,
                self.choice.get(),
                self.note.get(),
                expected=self.expected,
            )
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Decision not saved", str(error))
            return
        self.done = latest(self.db, self.alias)
        self.load(pending(self.rows, self.done))

    def zoom(self, event):
        if self.image is not None:
            if self.focus is None:
                x = (event.x - self.left) / self.scale
                y = (event.y - self.top) / self.scale
                if not (0 <= x < self.image.width and 0 <= y < self.image.height):
                    return
                self.focus = (x, y)
            else:
                self.focus = None
            self.draw()

    def draw(self, event=None):
        if getattr(self, "image", None) is None:
            return
        img = self.image.copy()
        if self.overlay.get() and self.first:
            pen = ImageDraw.Draw(img)
            for code, x, y, u, v in self.row["boxes"]:
                pen.rectangle(
                    (x, y, u, v),
                    outline="#ff8c1a" if code == "D40" else "#00efff",
                    width=3,
                )
                pen.text(
                    (x, y), code, fill="white", stroke_width=2, stroke_fill="black"
                )
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.scale = min(w / img.width, h / img.height) * (2.5 if self.focus else 1)
        size = tuple(max(1, round(n * self.scale)) for n in img.size)
        x, y = self.focus or (img.width / 2, img.height / 2)
        self.left = w / 2 - x * self.scale
        self.top = h / 2 - y * self.scale
        self.photo = ImageTk.PhotoImage(
            img.resize(size, Image.Resampling.LANCZOS), master=self.window
        )
        self.canvas.delete("all")
        self.canvas.create_image(self.left, self.top, image=self.photo, anchor="nw")
