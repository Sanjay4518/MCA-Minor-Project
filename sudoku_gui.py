"""Sudoku_gui.py
Main GUI for Sudoku project (generator, solver, custom, upload image)
Integrates:
 - sudoku_solver.py  (generate_puzzle, solve_sudoku, find_mistakes, etc.)
 - sudoku_image.py   (extract_puzzle_from_image)
Author:  Sanjay U Menon
"""

import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import traceback

# import your modules (they must be in same folder)
from sudoku_solver import generate_puzzle, solve_sudoku, find_mistakes, is_board_complete
from sudoku_image import extract_puzzle_from_image

# Theme & colors
BG = "#0B0F19"
ENTRY_USER_BG = "white"
ENTRY_USER_FG = "#064"        # user input color
ENTRY_OCR_BG = "#e6e6e6"      # light gray for OCR-filled cells
ENTRY_OCR_FG = "#000000"      # OCR digit color
ENTRY_DEFAULT_FG = "#64FFDA"  # cyan for empties / placeholders
STATUS_FG = "#9DE3B2"

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 880

class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Toolkit - Sanjay U Menon")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.configure(bg=BG)

        # 9x9 entry widgets
        self.entries = [[None for _ in range(9)] for _ in range(9)]

        # OCR tracking
        self.ocr_cells = [[False for _ in range(9)] for _ in range(9)]
        self.ocr_board = [[0 for _ in range(9)] for _ in range(9)]

        self.difficulty = tk.StringVar(value="Easy")
        self.grid_mode = None  # "main", "custom", "upload"
        self.preview_imgtk = None
        self.status = None

        self.create_homepage()

    # ---------------- utility ----------------
    def clear_window(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_error(self, title, msg):
        messagebox.showerror(title, msg)

    def show_info(self, title, msg):
        messagebox.showinfo(title, msg)

    # ---------------- grid builder ----------------
    def make_sudoku_grid(self, parent):
        """Create 9x9 visually separated grid (3x3 boxes). Returns containing frame."""
        grid_frame = tk.Frame(parent, bg=BG)
        for br in range(3):
            for bc in range(3):
                box = tk.Frame(grid_frame, bg="#00E676", bd=2, relief="solid")
                box.grid(row=br, column=bc, padx=4, pady=4)
                inner = tk.Frame(box, bg=BG)
                inner.pack(padx=2, pady=2)
                for i in range(3):
                    for j in range(3):
                        r = br*3 + i
                        c = bc*3 + j
                        e = tk.Entry(inner, width=3, font=("Consolas", 18, "bold"),
                                     justify="center", bg=ENTRY_USER_BG, fg=ENTRY_DEFAULT_FG,
                                     insertbackground=ENTRY_DEFAULT_FG, relief="flat")
                        e.grid(row=i, column=j, padx=6, pady=6, ipady=6)
                        self.entries[r][c] = e
        return grid_frame

    # ---------------- home page ----------------
    def create_homepage(self):
        self.clear_window()
        self.grid_mode = None

        tk.Label(self.root, text="Sudoku Toolkit", font=("Segoe UI", 30, "bold"),
                 bg=BG, fg="#00E5FF").pack(pady=(40, 8))
        tk.Label(self.root, text="By Sanjay U Menon", font=("Segoe UI", 12),
                 bg=BG, fg="#81D4FA").pack(pady=(0, 16))

        btn_style = {"font": ("Segoe UI", 14, "bold"), "width": 24, "height": 2,
                     "relief": "flat", "cursor": "hand2"}

        tk.Button(self.root, text="▶ Start Sudoku", command=self.open_main_interface,
                  bg="#00C853", fg=BG, **btn_style).pack(pady=8)
        tk.Button(self.root, text="✏️ Create Your Own Puzzle", command=self.open_custom_interface,
                  bg="#D500F9", fg="white", **btn_style).pack(pady=8)
        tk.Button(self.root, text="📁 Upload Puzzle Image", command=self.open_upload_interface,
                  bg="#FFC107", fg=BG, **btn_style).pack(pady=8)

        tk.Button(self.root, text="❌ Exit Program", command=self.root.quit,
                  bg="#FF1744", fg="white", font=("Segoe UI", 12, "bold"),
                  width=16, relief="flat").pack(side="bottom", pady=24)

    # ---------------- common helpers ----------------
    def read_grid(self):
        """Return 9x9 int grid from entries (0 for blanks)."""
        grid = [[0]*9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                val = self.entries[r][c].get().strip()
                if val.isdigit():
                    try:
                        n = int(val)
                        if 1 <= n <= 9:
                            grid[r][c] = n
                        else:
                            grid[r][c] = 0
                    except:
                        grid[r][c] = 0
                else:
                    grid[r][c] = 0
        return grid

    def fill_grid_from_board(self, board, mark_ocr=False):
        """Fill entries from board. If mark_ocr True, mark non-zero as OCR cells (light-gray)."""
        for r in range(9):
            for c in range(9):
                e = self.entries[r][c]
                e.config(state="normal")
                e.delete(0, "end")
                val = board[r][c]
                if val and val != 0:
                    e.insert(0, str(val))
                    if mark_ocr:
                        e.config(bg=ENTRY_OCR_BG, fg=ENTRY_OCR_FG)
                        self.ocr_cells[r][c] = True
                        self.ocr_board[r][c] = val
                    else:
                        e.config(bg=ENTRY_USER_BG, fg=ENTRY_OCR_FG)
                        self.ocr_cells[r][c] = False
                        self.ocr_board[r][c] = 0
                else:
                    e.config(bg=ENTRY_USER_BG, fg=ENTRY_DEFAULT_FG)
                    self.ocr_cells[r][c] = False
                    self.ocr_board[r][c] = 0

    def clear_grid(self):
        """Clear grid. In upload mode (CG1) keep OCR cells; else clear all."""
        if self.grid_mode == "upload":
            # Clear only non-OCR cells
            for r in range(9):
                for c in range(9):
                    if not self.ocr_cells[r][c]:
                        e = self.entries[r][c]
                        e.config(state="normal", bg=ENTRY_USER_BG, fg=ENTRY_DEFAULT_FG)
                        e.delete(0, "end")
            if self.status:
                self.status.config(text="Cleared user-entered cells (OCR cells preserved).")
        else:
            for r in range(9):
                for c in range(9):
                    e = self.entries[r][c]
                    e.config(state="normal", bg=ENTRY_USER_BG, fg=ENTRY_DEFAULT_FG)
                    e.delete(0, "end")
            # reset OCR tracking
            self.ocr_cells = [[False for _ in range(9)] for _ in range(9)]
            self.ocr_board = [[0 for _ in range(9)] for _ in range(9)]
            if self.status:
                self.status.config(text="Grid cleared 🧹")

    # ---------------- validation / mistakes ----------------
    def is_valid_grid(self, grid):
        # rows
        for r in range(9):
            nums = [x for x in grid[r] if x != 0]
            if len(nums) != len(set(nums)):
                return False
        # cols
        for c in range(9):
            col = [grid[r][c] for r in range(9) if grid[r][c] != 0]
            if len(col) != len(set(col)):
                return False
        # boxes
        for sr in range(0, 9, 3):
            for sc in range(0, 9, 3):
                vals = []
                for i in range(3):
                    for j in range(3):
                        v = grid[sr+i][sc+j]
                        if v != 0:
                            vals.append(v)
                if len(vals) != len(set(vals)):
                    return False
        return True

    def highlight_mistakes(self):
        """Use solver's find_mistakes to highlight conflicting cells (red fg)."""
        grid = self.read_grid()
        mistakes = find_mistakes(grid)
        # reset colors first
        for r in range(9):
            for c in range(9):
                if self.entries[r][c].get().isdigit():
                    if self.ocr_cells[r][c]:
                        self.entries[r][c].config(bg=ENTRY_OCR_BG, fg=ENTRY_OCR_FG)
                    else:
                        self.entries[r][c].config(bg=ENTRY_USER_BG, fg=ENTRY_USER_FG)
        if mistakes:
            for (r,c) in mistakes:
                try:
                    self.entries[r][c].config(fg="#FF5252")
                except:
                    pass
            if self.status:
                self.status.config(text="⚠️ Mistakes found (red numbers).")
        else:
            if self.status:
                self.status.config(text="✅ No mistakes detected.")

# ---------------- main interface (Start Sudoku) ----------------
    def open_main_interface(self):
        self.clear_window()
        self.grid_mode = "main"

        tk.Label(self.root, text="Sudoku Generator & Solver", font=("Segoe UI", 22, "bold"),
                 bg=BG, fg="#00E5FF").pack(pady=12)

        diff_frame = tk.Frame(self.root, bg=BG)
        diff_frame.pack()
        for d in ("Easy", "Medium", "Hard"):
            tk.Radiobutton(diff_frame, text=d, variable=self.difficulty, value=d,
                           font=("Segoe UI", 12), bg=BG, fg="#64FFDA", selectcolor=BG).pack(side="left", padx=12)

        main_frame = tk.Frame(self.root, bg=BG)
        main_frame.pack(pady=12)

        grid_frame = self.make_sudoku_grid(main_frame)
        grid_frame.grid(row=0, column=0, padx=(10, 40))

        side = tk.Frame(main_frame, bg=BG)
        side.grid(row=0, column=1, sticky="n")

        btn_cfg = {"font": ("Segoe UI", 12, "bold"), "width": 16, "relief": "flat", "cursor": "hand2"}
        tk.Button(side, text="🧹 Clear Grid", command=self.clear_grid, bg="#FF7043", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(side, text="✔ Check Mistakes", command=self.highlight_mistakes, bg="#D500F9", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(side, text="♻️ Generate Puzzle", command=self.generate_puzzle_action, bg="#00C853", fg=BG, **btn_cfg).pack(pady=8)
        tk.Button(side, text="✅ Solve Puzzle", command=self.solve_action, bg="#2979FF", fg="white", **btn_cfg).pack(pady=8)

        tk.Button(side, text="⬅ Back", command=self.create_homepage, bg="#37474F", fg="white",
                  font=("Segoe UI", 11, "bold"), width=14, relief="flat").pack(pady=(20, 4))

        self.status = tk.Label(side, text="Select difficulty and click Generate", bg=BG, fg=STATUS_FG,
                               font=("Segoe UI", 11), wraplength=180)
        self.status.pack()

    # ---------------- custom puzzle interface ----------------
    def open_custom_interface(self):
        self.clear_window()
        self.grid_mode = "custom"

        tk.Label(self.root, text="Create Your Own Puzzle", font=("Segoe UI", 22, "bold"),
                 bg=BG, fg="#00E5FF").pack(pady=12)

        main_frame = tk.Frame(self.root, bg=BG)
        main_frame.pack(pady=12)

        grid_frame = self.make_sudoku_grid(main_frame)
        grid_frame.grid(row=0, column=0, padx=(10, 40))

        side = tk.Frame(main_frame, bg=BG)
        side.grid(row=0, column=1, sticky="n")

        btn_cfg = {"font": ("Segoe UI", 12, "bold"), "width": 16, "relief": "flat", "cursor": "hand2"}
        tk.Button(side, text="🧹 Clear Grid", command=self.clear_grid, bg="#FF7043", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(side, text="✔ Check Mistakes", command=self.highlight_mistakes, bg="#D500F9", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(side, text="✅ Solve Puzzle", command=self.solve_action, bg="#00E676", fg=BG, **btn_cfg).pack(pady=8)
        tk.Button(side, text="⬅ Back", command=self.create_homepage, bg="#37474F", fg="white",
                  font=("Segoe UI", 11, "bold"), width=14, relief="flat").pack(pady=(20, 4))

        self.status = tk.Label(side, text="Enter your puzzle and click Solve", bg=BG, fg=STATUS_FG,
                               font=("Segoe UI", 11), wraplength=170)
        self.status.pack()

    # ---------------- upload image interface (Preview LEFT, grid center, buttons right) ----------------
    def open_upload_interface(self):
        self.clear_window()
        self.grid_mode = "upload"

        tk.Label(self.root, text="Upload Sudoku Image", font=("Segoe UI", 22, "bold"),
                 bg=BG, fg="#00E5FF").pack(pady=10)

        main_frame = tk.Frame(self.root, bg=BG)
        main_frame.pack(pady=6, fill="both", expand=False)

        # LEFT: preview column
        left_col = tk.Frame(main_frame, bg=BG)
        left_col.grid(row=0, column=0, sticky="n", padx=(6,12))

        self.preview_label = tk.Label(left_col, bg=BG)
        self.preview_label.pack(pady=6)

        # CENTER: grid
        center_col = tk.Frame(main_frame, bg=BG)
        center_col.grid(row=0, column=1, padx=(0,40))

        grid_frame = self.make_sudoku_grid(center_col)
        grid_frame.pack()

        # RIGHT: buttons
        right_col = tk.Frame(main_frame, bg=BG)
        right_col.grid(row=0, column=2, sticky="n")

        btn_cfg = {"font": ("Segoe UI", 12, "bold"), "width": 18, "relief": "flat", "cursor": "hand2"}
        tk.Button(right_col, text="✔ Check Mistakes", command=self.highlight_mistakes, bg="#D500F9", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(right_col, text="🧹 Clear Grid", command=self.clear_grid, bg="#FF7043", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(right_col, text="✅ Solve Puzzle", command=self.solve_action, bg="#2979FF", fg="white", **btn_cfg).pack(pady=8)
        tk.Button(right_col, text="📁 Upload Image", command=self.handle_upload_image, bg="#FFC107", fg=BG, **btn_cfg).pack(pady=8)

        # bottom bar with back and status
        bottom_bar = tk.Frame(self.root, bg=BG)
        bottom_bar.pack(side="bottom", fill="x", pady=(10,12))

        tk.Button(bottom_bar, text="⬅ Back", command=self.create_homepage, bg="#37474F", fg="white",
                  font=("Segoe UI", 11, "bold"), width=10, relief="flat").pack(side="left", padx=12)

        self.status = tk.Label(bottom_bar, text="Upload an image (PNG/JPG) — preview appears left", bg=BG, fg=STATUS_FG,
                               font=("Segoe UI", 11), wraplength=600, justify="center")
        self.status.pack(side="left", expand=True, fill="x")

    # ---------------- upload handler ----------------
    def handle_upload_image(self):
        path = filedialog.askopenfilename(title="Select Sudoku Image",
                                          filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")])
        if not path:
            return

        # always show preview first (user wanted preview visible even if OCR fails)
        try:
            pil = Image.open(path)
            pil_thumb = pil.copy()
            pil_thumb.thumbnail((180, 180))
            self.preview_imgtk = ImageTk.PhotoImage(pil_thumb)
            self.preview_label.config(image=self.preview_imgtk)
        except Exception:
            # if preview fails, keep going but warn later
            pass

        self.status.config(text="Processing image — trying to detect puzzle...")
        self.root.update()

        # call OCR extraction; handle exceptions and still keep preview visible
        try:
            board, preview = extract_puzzle_from_image(path)
        except Exception as e:
            # keep preview (already set above) and show helpful message
            err = str(e)
            self.show_error("Image processing failed", f"Could not extract puzzle from image.\nReason: {err}")
            self.status.config(text="Upload failed — try a clearer or closer image.")
            return

        # Sanity check: count filled
        flat = sum(board, [])
        filled = sum(1 for v in flat if v != 0)
        if filled < 8:
            # too few recognized -> warn but still show preview
            self.show_error("OCR result incomplete", "Detected very few digits. Try a clearer or closer image.")
            self.status.config(text="OCR incomplete — detected too few digits.")
            # still fill what we got (user can edit)
            self.fill_grid_from_board(board, mark_ocr=True)
            return

        # display preview (use preview from extractor if available)
        try:
            preview_resized = preview.copy()
            preview_resized.thumbnail((180, 180))
            self.preview_imgtk = ImageTk.PhotoImage(preview_resized)
            self.preview_label.config(image=self.preview_imgtk)
        except Exception:
            pass

        # fill board and mark OCR flags
        self.fill_grid_from_board(board, mark_ocr=True)
        self.status.config(text=f"Image processed — detected {filled} cells. Edit if needed and press Solve.")

    # ---------------- generate action ----------------
    def generate_puzzle_action(self):
        self.status.config(text="Generating puzzle...")
        self.root.update()
        diff = self.difficulty.get()
        try:
            puzzle = generate_puzzle(difficulty=diff.lower())
        except Exception:
            # fallback if signature differs
            puzzle = generate_puzzle(diff.lower()) if callable(generate_puzzle) else None
        if puzzle:
            self.fill_grid_from_board(puzzle, mark_ocr=False)
            # clear OCR flags (these are generated clues, not OCR)
            self.ocr_cells = [[False for _ in range(9)] for _ in range(9)]
            self.ocr_board = [[0 for _ in range(9)] for _ in range(9)]
            self.status.config(text=f"{diff} puzzle generated.")
        else:
            self.show_error("Generate error", "Could not generate puzzle.")

    # ---------------- solve action ----------------
    def solve_action(self):
        grid = self.read_grid()
        if not self.is_valid_grid(grid):
            self.show_error("Invalid puzzle", "Duplicate values detected (row/column/box). Fix before solving.")
            self.status.config(text="Invalid puzzle — fix duplicates.")
            return

        # Make a copy and solve using solver
        board_copy = [row[:] for row in grid]
        solved = solve_sudoku(board_copy)
        if not solved:
            self.show_error("No solution", "No valid solution found for this puzzle.")
            self.status.config(text="No solution.")
            return

        # Write back solution and mark all as solved (normal user bg)
        for r in range(9):
            for c in range(9):
                e = self.entries[r][c]
                e.config(state="normal")
                e.delete(0, "end")
                e.insert(0, str(board_copy[r][c]))
                e.config(bg=ENTRY_USER_BG, fg=ENTRY_OCR_FG)
        self.status.config(text="Solved successfully ✓")

# ---------------- run app ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()
