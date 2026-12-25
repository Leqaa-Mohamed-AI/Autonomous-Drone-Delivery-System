import time
import tkinter as tk
from tkinter import ttk

from algorithms import ALGORITHMS
from environment import (
    BUILDING,
    CLEAR,
    GOAL,
    SIZE,
    START,
    WIND,
    battery_cost,
    create_grid,
)


# =============================================================================
# 4. GUI
# =============================================================================
CELL = 38
COLORS = {CLEAR: "#e8f4fd", WIND: "#ffd27f", BUILDING: "#555555"}
EXPLORED_COLORS = {CLEAR: "#c9b8f0", WIND: "#e3a98f"}
PATH, START_COLOR, GOAL_COLOR = "#1f6feb", "#2da44e", "#cf222e"
NEXT_TYPE = {CLEAR: WIND, WIND: BUILDING, BUILDING: CLEAR}
GA_NAME = "Genetic Algorithm"


class DroneApp:
    def __init__(self, root):
        self.root = root
        root.title("Drone Delivery - Pathfinding Comparison")
        self.grid = create_grid()
        self.path, self.explored, self.job = None, [], None
        self.show_explored = tk.BooleanVar(value=True)
        self.cell = CELL

        # ---- scrollable page: everything lives inside self.content ----
        outer = tk.Frame(root)
        outer.pack(fill="both", expand=True)
        hbar = ttk.Scrollbar(outer, orient="horizontal")
        vbar = ttk.Scrollbar(outer, orient="vertical")
        self.scroll = tk.Canvas(outer, highlightthickness=0,
                                xscrollcommand=hbar.set, yscrollcommand=vbar.set)
        hbar.config(command=self.scroll.xview)
        vbar.config(command=self.scroll.yview)
        hbar.pack(side="bottom", fill="x")
        vbar.pack(side="right", fill="y")
        self.scroll.pack(side="left", fill="both", expand=True)

        self.content = tk.Frame(self.scroll)
        self.window_id = self.scroll.create_window((0, 0), window=self.content,
                                                   anchor="nw")
        self.content.bind("<Configure>", self.update_scroll_region)
        self.scroll.bind("<Configure>", self.on_window_resize)
        root.bind_all("<MouseWheel>", self.on_wheel)   # Windows / macOS
        root.bind_all("<Button-4>", self.on_wheel)     # Linux
        root.bind_all("<Button-5>", self.on_wheel)

        content = self.content
        self.canvas = tk.Canvas(content, width=SIZE * CELL, height=SIZE * CELL)
        self.canvas.pack(padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.edit_cell)

        bar = tk.Frame(content)
        bar.pack()
        self.algo_var = tk.StringVar(value=list(ALGORITHMS)[0])
        ttk.Combobox(bar, textvariable=self.algo_var, values=list(ALGORITHMS),
                     state="readonly", width=26).pack(side="left", padx=4)
        tk.Button(bar, text="Run", command=self.run).pack(side="left", padx=4)
        tk.Button(bar, text="Clear Path", command=self.clear).pack(side="left", padx=4)
        tk.Button(bar, text="Reset Map", command=self.reset).pack(side="left", padx=4)

        bar2 = tk.Frame(content)
        bar2.pack(pady=(4, 0))
        tk.Label(bar2, text="Seed (GA only):").pack(side="left")
        self.seed = tk.Entry(bar2, width=6)
        self.seed.insert(0, "42")
        self.seed.pack(side="left")
        tk.Checkbutton(bar2, text="Show explored", variable=self.show_explored,
                       command=self.draw).pack(side="left", padx=8)

        self.info = tk.Label(content, text="Choose an algorithm and press Run",
                             font=("Arial", 11), justify="center")
        self.info.pack(pady=6)

        # Comparison table: latest run of each algorithm on the current map
        columns = ("algo", "time", "length", "cost", "expanded")
        self.table = ttk.Treeview(content, columns=columns, show="headings",
                                  height=5)
        for col, title, width in (("algo", "Algorithm", 170), ("time", "Time (ms)", 80),
                                  ("length", "Length", 60), ("cost", "Battery", 60),
                                  ("expanded", "Expanded", 80)):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="center")
        self.table.pack()
        self.table_rows = {}

        tk.Label(content, text="Light blue = clear (1)   Orange = wind (5)   "
                 "Gray = building\nPurple = explored   Blue line = final path\n"
                 "Click a cell to change its type").pack(pady=(8, 8))
        self.draw()

        # Open at the full content size, but never larger than the screen
        root.update_idletasks()
        width = min(content.winfo_reqwidth() + 24, root.winfo_screenwidth() - 80)
        height = min(content.winfo_reqheight() + 24, root.winfo_screenheight() - 120)
        root.geometry(f"{width}x{height}")
        root.minsize(300, 250)

    # ------------------------------------------------------------- scrolling
    def update_scroll_region(self, event=None):
        """Keep the content centered and the scroll area equal to its size."""
        view_w = self.scroll.winfo_width()
        content_w = self.content.winfo_reqwidth()
        content_h = self.content.winfo_reqheight()
        self.scroll.coords(self.window_id, max(0, (view_w - content_w) // 2), 0)
        self.scroll.configure(scrollregion=(0, 0, max(view_w, content_w), content_h))

    def on_window_resize(self, event):
        """Scale the map with the window width (the rest of the page scrolls)."""
        cell = max(20, min(48, (event.width - 40) // SIZE))
        if cell != self.cell:
            self.cell = cell
            self.canvas.config(width=SIZE * cell, height=SIZE * cell)
            self.draw()
        self.update_scroll_region()

    def on_wheel(self, event):
        if event.num == 4:
            step = -1
        elif event.num == 5:
            step = 1
        else:
            step = -1 if event.delta > 0 else 1
        self.scroll.yview_scroll(step, "units")

    # --------------------------------------------------------------- drawing
    def box(self, cell, color):
        r, c = cell
        self.canvas.create_rectangle(c * self.cell, r * self.cell,
                                     (c + 1) * self.cell, (r + 1) * self.cell,
                                     fill=color, outline="white")

    def center(self, cell):
        r, c = cell
        return c * self.cell + self.cell // 2, r * self.cell + self.cell // 2

    def draw(self, steps=None):
        """Redraw the map; 'steps' limits how much of the path is shown."""
        self.canvas.delete("all")
        explored = set(self.explored) if self.show_explored.get() else set()
        for r in range(SIZE):
            for c in range(SIZE):
                kind = self.grid[r][c]
                color = COLORS[kind]
                if (r, c) in explored and kind in EXPLORED_COLORS:
                    color = EXPLORED_COLORS[kind]
                self.box((r, c), color)
        self.box(START, START_COLOR)
        self.box(GOAL, GOAL_COLOR)
        for cell, letter in ((START, "S"), (GOAL, "G")):
            self.canvas.create_text(*self.center(cell), text=letter, fill="white",
                                    font=("Arial", 14, "bold"))
        if self.path:
            shown = self.path[:(len(self.path) if steps is None else steps + 1)]
            for a, b in zip(shown, shown[1:]):
                self.canvas.create_line(*self.center(a), *self.center(b),
                                        fill=PATH, width=max(2, self.cell // 8),
                                        capstyle="round")
            x, y = self.center(shown[-1])
            k = self.cell // 4
            self.canvas.create_oval(x - k, y - k, x + k, y + k, fill="black")

    def stop_animation(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None

    def animate(self, step=0):
        self.draw(step)
        self.job = (self.root.after(100, self.animate, step + 1)
                    if step < len(self.path) - 1 else None)

    # ------------------------------------------------------------------- run
    def run(self):
        self.stop_animation()
        name = self.algo_var.get()
        args = (self.grid, START, GOAL)
        if name == GA_NAME:
            try:
                args += (int(self.seed.get()),)
            except ValueError:
                self.info.config(text="Seed must be a whole number")
                return

        # Same timing method for every algorithm
        start_time = time.perf_counter()
        path, explored, expanded = ALGORITHMS[name](*args)
        elapsed_ms = (time.perf_counter() - start_time) * 1000

        self.path, self.explored = path, explored
        stats = f"Nodes expanded: {expanded}   Time: {elapsed_ms:.3f} ms"
        if path:
            length = len(path) - 1
            cost = battery_cost(self.grid, path)
            self.info.config(text=f"{name}\nLength: {length}   "
                             f"Battery: {cost}   {stats}")
            self.animate()
        else:
            length = cost = "-"
            self.info.config(text=f"{name}\nNo path found!   {stats}")
            self.draw()

        values = (name, f"{elapsed_ms:.3f}", length, cost, expanded)
        if name in self.table_rows:
            self.table.item(self.table_rows[name], values=values)
        else:
            self.table_rows[name] = self.table.insert("", "end", values=values)

    def clear(self):
        self.stop_animation()
        self.path, self.explored = None, []
        self.info.config(text="Choose an algorithm and press Run")
        self.draw()

    def clear_table(self):
        self.table.delete(*self.table.get_children())
        self.table_rows = {}

    def reset(self):
        self.grid = create_grid()
        self.clear_table()
        self.clear()

    def edit_cell(self, event):
        cell = (event.y // self.cell, event.x // self.cell)
        r, c = cell
        if 0 <= r < SIZE and 0 <= c < SIZE and cell not in (START, GOAL):
            self.grid[r][c] = NEXT_TYPE[self.grid[r][c]]
            self.clear_table()   # old results belong to the old map
            self.clear()


if __name__ == "__main__":
    window = tk.Tk()
    DroneApp(window)
    window.mainloop()
