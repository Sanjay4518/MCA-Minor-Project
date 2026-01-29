# ============================================
# sudoku_image.py
# Robust OCR for clean Sudoku images
# Tuned for high-contrast printed grids
# ============================================

import cv2
import numpy as np
from PIL import Image
import pytesseract

# CHANGE ONLY IF TESSERACT IS ELSEWHERE
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# ------------------------------------------------
# MAIN FUNCTION CALLED BY GUI
# ------------------------------------------------
def extract_puzzle_from_image(image_path):
    """
    Returns:
        board  -> 9x9 list of ints (0 for blank)
        preview -> PIL Image for GUI preview
    """

    # ---- load image ----
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Could not read image")

    preview = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # ---- strong threshold (image like yours needs this) ----
    thresh = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        11,
        2
    )

    # ---- find largest contour = sudoku grid ----
    contours, _ = cv2.findContours(
        thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    largest = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest)

    grid = gray[y:y+h, x:x+w]

    # ---- resize to square ----
    size = max(w, h)
    grid = cv2.resize(grid, (size, size))

    cell_size = size // 9

    board = [[0 for _ in range(9)] for _ in range(9)]

    # ---- OCR CONFIG (STRICT) ----
    ocr_config = (
        "--psm 10 "
        "-c tessedit_char_whitelist=123456789"
    )

    # ---- process each cell ----
    for r in range(9):
        for c in range(9):
            cell = grid[
                r*cell_size:(r+1)*cell_size,
                c*cell_size:(c+1)*cell_size
            ]

            # crop margins (avoid grid lines)
            margin = int(cell_size * 0.2)
            cell = cell[margin:-margin, margin:-margin]

            if cell.size == 0:
                continue

            # binarize cell
            _, cell_bin = cv2.threshold(
                cell, 0, 255,
                cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
            )

            # remove noise
            kernel = np.ones((2, 2), np.uint8)
            cell_bin = cv2.morphologyEx(cell_bin, cv2.MORPH_OPEN, kernel)

            # count ink — skip empty cells
            if cv2.countNonZero(cell_bin) < 120:
                continue

            # OCR
            text = pytesseract.image_to_string(
                cell_bin,
                config=ocr_config
            ).strip()

            if text.isdigit():
                board[r][c] = int(text)

    return board, preview

