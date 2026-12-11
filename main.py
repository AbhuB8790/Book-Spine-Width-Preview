"""
Book Spine Width Preview
A Tkinter application to estimate and visualise book spine width
based on page count and paper thickness.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import math


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CANVAS_W = 480
CANVAS_H = 340

COVER_H = 240          # visual height of book covers on canvas
COVER_W = 110          # visual width of each cover
BOOK_TOP_Y = 50        # y-coordinate of top edge of book on canvas
BOOK_BOT_Y = BOOK_TOP_Y + COVER_H

MIN_SPINE_PX = 6       # minimum spine width in pixels (so thin books are visible)
MAX_SPINE_PX = 120     # cap so very thick books don't overflow canvas

# Colours
COL_FRONT   = "#4a90d9"   # front cover
COL_BACK    = "#2c5f8a"   # back cover
COL_SPINE   = "#e8a020"   # spine
COL_PAGES   = "#f5f0e8"   # page-block edge
COL_ARROW   = "#c0392b"   # measurement arrow
COL_BG      = "#f0f4f8"   # app background
COL_PANEL   = "#ffffff"   # result panel background
COL_HEADER  = "#2c3e50"   # header text


# ---------------------------------------------------------------------------
# Helper: spine width in pixels from mm value
# ---------------------------------------------------------------------------
def mm_to_px(spine_mm: float) -> int:
    """
    Map a spine width in mm to a pixel width for the canvas drawing.
    Uses a logarithmic-like scale so both thin and thick books look good.
    """
    # Scale: 1 mm → ~2 px, capped between MIN and MAX
    raw = spine_mm * 2.0
    clamped = max(MIN_SPINE_PX, min(MAX_SPINE_PX, raw))
    return int(clamped)


# ---------------------------------------------------------------------------
# Main Application Class
# ---------------------------------------------------------------------------
class BookSpineApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Book Spine Width Preview")
        self.configure(bg=COL_BG)
        self.resizable(False, False)

        # StringVars for inputs
        self.var_pages     = tk.StringVar(value="200")
        self.var_thickness = tk.StringVar(value="0.10")

        self._build_ui()
        self._draw_book(spine_mm=None)   # draw default illustration

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        """Build and arrange all widgets."""
        # ---- Top title bar ----
        title_frame = tk.Frame(self, bg=COL_HEADER, pady=8)
        title_frame.pack(fill=tk.X)
        tk.Label(
            title_frame,
            text="📖  Book Spine Width Preview",
            font=("Segoe UI", 15, "bold"),
            bg=COL_HEADER, fg="white"
        ).pack()

        # ---- Main content area ----
        content = tk.Frame(self, bg=COL_BG, padx=14, pady=10)
        content.pack(fill=tk.BOTH, expand=True)

        # Left column: inputs + results
        left = tk.Frame(content, bg=COL_BG)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))

        self._build_input_panel(left)
        self._build_result_panel(left)
        self._build_buttons(left)

        # Right column: canvas drawing
        right = tk.Frame(content, bg=COL_BG)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_canvas(right)

        # ---- Status / disclaimer bar ----
        status_frame = tk.Frame(self, bg="#dce4ed", pady=4)
        status_frame.pack(fill=tk.X)
        tk.Label(
            status_frame,
            text="Note: estimates paper block thickness only — excludes covers, glue, binding allowances and compression.",
            font=("Segoe UI", 8),
            bg="#dce4ed", fg="#555"
        ).pack()

    def _build_input_panel(self, parent):
        """Create the numeric input section."""
        frame = tk.LabelFrame(
            parent, text="Inputs", font=("Segoe UI", 10, "bold"),
            bg=COL_BG, fg=COL_HEADER, padx=10, pady=8
        )
        frame.pack(fill=tk.X, pady=(0, 8))

        # Page Count
        tk.Label(frame, text="Page Count:", bg=COL_BG,
                 font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=4)
        tk.Entry(frame, textvariable=self.var_pages, width=12,
                 font=("Segoe UI", 11)).grid(row=0, column=1, padx=(8, 0), pady=4)

        # Paper Thickness
        tk.Label(frame, text="Paper Thickness (mm/sheet):", bg=COL_BG,
                 font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=4)
        tk.Entry(frame, textvariable=self.var_thickness, width=12,
                 font=("Segoe UI", 11)).grid(row=1, column=1, padx=(8, 0), pady=4)

    def _build_result_panel(self, parent):
        """Create the result display section."""
        frame = tk.LabelFrame(
            parent, text="Results", font=("Segoe UI", 10, "bold"),
            bg=COL_PANEL, fg=COL_HEADER, padx=10, pady=8
        )
        frame.pack(fill=tk.X, pady=(0, 8))

        labels = [
            ("Total Pages:",          "lbl_total_pages"),
            ("Number of Sheets:",     "lbl_sheets"),
            ("Paper Thickness:",      "lbl_thickness_out"),
            ("Spine Width (mm):",     "lbl_spine_mm"),
            ("Spine Width (cm):",     "lbl_spine_cm"),
        ]

        self._result_vars = {}
        for i, (text, key) in enumerate(labels):
            tk.Label(frame, text=text, bg=COL_PANEL,
                     font=("Segoe UI", 10), anchor="w", width=22
                     ).grid(row=i, column=0, sticky="w", pady=2)
            var = tk.StringVar(value="—")
            self._result_vars[key] = var
            lbl = tk.Label(frame, textvariable=var, bg=COL_PANEL,
                           font=("Segoe UI", 10, "bold"),
                           fg=COL_HEADER, anchor="w", width=14)
            lbl.grid(row=i, column=1, sticky="w", pady=2)

    def _build_buttons(self, parent):
        """Create the action buttons."""
        frame = tk.Frame(parent, bg=COL_BG)
        frame.pack(fill=tk.X)

        btn_style = {"font": ("Segoe UI", 10, "bold"), "relief": "flat",
                     "cursor": "hand2", "pady": 6, "padx": 10}

        tk.Button(
            frame, text="▶  Calculate Spine Width",
            bg="#27ae60", fg="white",
            command=self._calculate,
            **btn_style
        ).pack(fill=tk.X, pady=(0, 4))

        tk.Button(
            frame, text="↺  Reset to Defaults",
            bg="#2980b9", fg="white",
            command=self._reset,
            **btn_style
        ).pack(fill=tk.X, pady=(0, 4))

        tk.Button(
            frame, text="✕  Clear Inputs",
            bg="#c0392b", fg="white",
            command=self._clear,
            **btn_style
        ).pack(fill=tk.X)

    def _build_canvas(self, parent):
        """Create the Tkinter Canvas for the book illustration."""
        tk.Label(
            parent, text="Book Illustration", bg=COL_BG,
            font=("Segoe UI", 10, "bold"), fg=COL_HEADER
        ).pack(pady=(0, 4))

        self.canvas = tk.Canvas(
            parent, width=CANVAS_W, height=CANVAS_H,
            bg="white", highlightthickness=1, highlightbackground="#ccc"
        )
        self.canvas.pack()

    # ------------------------------------------------------------------
    # Business Logic
    # ------------------------------------------------------------------
    def _validate_inputs(self):
        """
        Validate user inputs.
        Returns (pages, thickness) on success, raises ValueError with a
        descriptive message on failure.
        """
        raw_pages = self.var_pages.get().strip()
        raw_thick = self.var_thickness.get().strip()

        # --- page count ---
        if not raw_pages:
            raise ValueError("Page Count cannot be empty.")
        try:
            pages = float(raw_pages)
        except ValueError:
            raise ValueError(f"Page Count must be a number. Got: '{raw_pages}'")
        if pages != int(pages):
            raise ValueError("Page Count must be a whole number (integer).")
        pages = int(pages)
        if pages <= 0:
            raise ValueError("Page Count must be a positive whole number.")

        # --- paper thickness ---
        if not raw_thick:
            raise ValueError("Paper Thickness cannot be empty.")
        try:
            thickness = float(raw_thick)
        except ValueError:
            raise ValueError(f"Paper Thickness must be a number. Got: '{raw_thick}'")
        if thickness <= 0:
            raise ValueError("Paper Thickness must be a positive number (e.g. 0.10).")

        return pages, thickness

    def _calculate(self):
        """Validate inputs, compute spine width, update results and redraw."""
        try:
            pages, thickness = self._validate_inputs()
        except ValueError as err:
            messagebox.showerror("Invalid Input", str(err))
            return

        # Calculation
        sheets    = math.ceil(pages / 2)
        spine_mm  = sheets * thickness
        spine_cm  = spine_mm / 10.0

        # Update result labels
        self._result_vars["lbl_total_pages"].set(str(pages))
        self._result_vars["lbl_sheets"].set(str(sheets))
        self._result_vars["lbl_thickness_out"].set(f"{thickness:.4f} mm")
        self._result_vars["lbl_spine_mm"].set(f"{spine_mm:.2f} mm")
        self._result_vars["lbl_spine_cm"].set(f"{spine_cm:.4f} cm")

        # Redraw book illustration
        self._draw_book(spine_mm=spine_mm)

    def _reset(self):
        """Reset inputs to defaults and clear results."""
        self.var_pages.set("200")
        self.var_thickness.set("0.10")
        for var in self._result_vars.values():
            var.set("—")
        self._draw_book(spine_mm=None)

    def _clear(self):
        """Clear all input fields and results."""
        self.var_pages.set("")
        self.var_thickness.set("")
        for var in self._result_vars.values():
            var.set("—")
        self._draw_book(spine_mm=None)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def _draw_book(self, spine_mm):
        """
        Draw a simple book illustration on the canvas.
        Shows back cover, page block edge, spine and front cover.
        If spine_mm is None, draws a default placeholder illustration.
        """
        c = self.canvas
        c.delete("all")

        # ---- Determine spine pixel width ----
        if spine_mm is None:
            spine_px = 20          # placeholder default
            label_text = "?"
        else:
            spine_px = mm_to_px(spine_mm)
            label_text = f"{spine_mm:.2f} mm"

        # ---- Layout: centre the whole book horizontally ----
        total_book_w = COVER_W + spine_px + COVER_W
        left_x = (CANVAS_W - total_book_w) // 2

        x_back_l  = left_x
        x_back_r  = left_x + COVER_W
        x_spine_l = x_back_r
        x_spine_r = x_spine_l + spine_px
        x_front_l = x_spine_r
        x_front_r = x_front_l + COVER_W
        top_y     = BOOK_TOP_Y
        bot_y     = BOOK_BOT_Y

        # ---- Shadow ----
        c.create_rectangle(
            x_back_l + 4, top_y + 4, x_front_r + 4, bot_y + 4,
            fill="#cccccc", outline=""
        )

        # ---- Back cover ----
        c.create_rectangle(x_back_l, top_y, x_back_r, bot_y,
                           fill=COL_BACK, outline="#1a3d5c", width=2)
        # "Back" label on back cover
        c.create_text(
            (x_back_l + x_back_r) // 2, (top_y + bot_y) // 2,
            text="Back\nCover", fill="white",
            font=("Segoe UI", 9, "bold"), justify="center"
        )

        # ---- Page-block edge (visible at top and bottom) ----
        # Subtle page lines at top/bottom
        for offset in range(1, min(6, spine_px + 1)):
            c.create_line(
                x_spine_l + offset, top_y + 2,
                x_spine_r - offset, top_y + 2,
                fill=COL_PAGES, width=1
            )

        # ---- Spine ----
        c.create_rectangle(x_spine_l, top_y, x_spine_r, bot_y,
                           fill=COL_SPINE, outline="#b07010", width=2)

        # ---- Spine label (title placeholder) ----
        spine_mid_x = (x_spine_l + x_spine_r) // 2
        spine_mid_y = (top_y + bot_y) // 2
        if spine_px >= 16:
            c.create_text(
                spine_mid_x, spine_mid_y,
                text="SPINE",
                fill="#5a3000", font=("Segoe UI", 8, "bold"),
                angle=90, justify="center"
            )

        # ---- Front cover ----
        c.create_rectangle(x_front_l, top_y, x_front_r, bot_y,
                           fill=COL_FRONT, outline="#2a5a8a", width=2)
        # Decorative lines on front cover
        for line_y in range(top_y + 20, bot_y - 10, 18):
            c.create_line(x_front_l + 12, line_y, x_front_r - 12, line_y,
                          fill="#7ab8e8", width=1)
        c.create_text(
            (x_front_l + x_front_r) // 2, (top_y + bot_y) // 2,
            text="Front\nCover", fill="white",
            font=("Segoe UI", 9, "bold"), justify="center"
        )

        # ---- Measurement arrow across the spine ----
        arrow_y = bot_y + 28
        # Left arrowhead line
        c.create_line(x_spine_l, arrow_y, x_spine_r, arrow_y,
                      fill=COL_ARROW, width=2,
                      arrow=tk.BOTH, arrowshape=(8, 10, 4))
        # Tick marks
        c.create_line(x_spine_l, arrow_y - 8, x_spine_l, arrow_y + 8,
                      fill=COL_ARROW, width=2)
        c.create_line(x_spine_r, arrow_y - 8, x_spine_r, arrow_y + 8,
                      fill=COL_ARROW, width=2)

        # Measurement label
        c.create_text(
            spine_mid_x, arrow_y + 18,
            text=label_text,
            fill=COL_ARROW, font=("Segoe UI", 10, "bold")
        )

        # ---- Canvas legend ----
        c.create_text(
            CANVAS_W // 2, CANVAS_H - 12,
            text="Visual scale: 1 mm ≈ 2 px  |  spine capped at 120 px for display",
            fill="#999", font=("Segoe UI", 7)
        )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app = BookSpineApp()
    app.mainloop()
