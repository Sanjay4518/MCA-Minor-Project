# ============================================
#  sudoku_solver.py
#  Solver + Checker + Random Puzzle Generator
# ============================================

import random
import copy

# ---------------------------------------------------------
# UTILITY: CHECK IF PLACEMENT IS VALID
# ---------------------------------------------------------
def is_valid(board, row, col, num):
    """Check if placing num in board[row][col] is valid."""
    
    # Check row
    for c in range(9):
        if board[row][c] == num:
            return False

    # Check column
    for r in range(9):
        if board[r][col] == num:
            return False

    # Check 3x3 box
    start_r = (row // 3) * 3
    start_c = (col // 3) * 3

    for r in range(start_r, start_r + 3):
        for c in range(start_c, start_c + 3):
            if board[r][c] == num:
                return False

    return True


# ---------------------------------------------------------
# BACKTRACKING SOLVER
# ---------------------------------------------------------
def solve_sudoku(board):
    """Solves the Sudoku puzzle using backtracking."""
    
    empty = find_empty_cell(board)
    if not empty:
        return True  # Puzzle solved
    
    row, col = empty

    for num in range(1, 10):
        if is_valid(board, row, col, num):
            board[row][col] = num

            if solve_sudoku(board):
                return True

            board[row][col] = 0  # backtrack

    return False


def find_empty_cell(board):
    """Return (row, col) of first empty cell (0), else None."""
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return (r, c)
    return None

# ---------------------------------------------------------
# CHECK MISTAKES IN BOARD
# ---------------------------------------------------------
def find_mistakes(board):
    """
    Returns a list of incorrect cell positions as (row, col).
    A mistake means:
        - A duplicate in row/column/box
        - A number outside 1–9
    """
    mistakes = []

    # Check rows
    for r in range(9):
        seen = {}
        for c in range(9):
            num = board[r][c]
            if num != 0:
                if num in seen:
                    mistakes.append((r, c))
                    mistakes.append((r, seen[num]))
                else:
                    seen[num] = c

    # Check columns
    for c in range(9):
        seen = {}
        for r in range(9):
            num = board[r][c]
            if num != 0:
                if num in seen:
                    mistakes.append((r, c))
                    mistakes.append((seen[num], c))
                else:
                    seen[num] = r

    # Check 3×3 boxes
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            seen = {}
            for r in range(br, br + 3):
                for c in range(bc, bc + 3):
                    num = board[r][c]
                    if num != 0:
                        if num in seen:
                            mistakes.append((r, c))
                            mistakes.append(seen[num])
                        else:
                            seen[num] = (r, c)

    # Remove duplicates
    mistakes = list(set(mistakes))
    return mistakes

# ---------------------------------------------------------
# CREATE A FULLY SOLVED RANDOM BOARD
# ---------------------------------------------------------
def generate_full_board():
    """Generates a completely solved valid Sudoku board."""
    
    board = [[0 for _ in range(9)] for _ in range(9)]
    numbers = list(range(1, 10))

    def fill():
        empty = find_empty_cell(board)
        if not empty:
            return True
        r, c = empty

        random.shuffle(numbers)
        for num in numbers:
            if is_valid(board, r, c, num):
                board[r][c] = num
                if fill():
                    return True
                board[r][c] = 0
        return False

    fill()
    return board


# ---------------------------------------------------------
# REMOVE NUMBERS TO CREATE PUZZLE OF GIVEN DIFFICULTY
# ---------------------------------------------------------
def generate_puzzle(difficulty="easy"):
    """
    Generates a Sudoku puzzle with holes based on difficulty:
    Easy   → remove ~40 numbers
    Medium → remove ~50 numbers
    Hard   → remove ~55–60 numbers
    """
    full = generate_full_board()
    puzzle = copy.deepcopy(full)

    if difficulty == "easy":
        remove_count = 40
    elif difficulty == "medium":
        remove_count = 50
    else:
        remove_count = 58

    attempts = remove_count
    while attempts > 0:
        r = random.randint(0, 8)
        c = random.randint(0, 8)
        if puzzle[r][c] != 0:
            puzzle[r][c] = 0
            attempts -= 1

    return puzzle
# ---------------------------------------------------------
# HELPER: COPY BOARD
# ---------------------------------------------------------
def copy_board(board):
    return [row[:] for row in board]


# ---------------------------------------------------------
# VALIDATE FULL BOARD COMPLETION
# ---------------------------------------------------------
def is_board_complete(board):
    """Returns True if board has no zeros."""
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return False
    return True


# ---------------------------------------------------------
# PRETTY PRINT (for debugging)
# ---------------------------------------------------------
def print_board(board):
    """Prints Sudoku board nicely in console."""
    for r in range(9):
        if r % 3 == 0 and r != 0:
            print("-" * 21)
        for c in range(9):
            if c % 3 == 0 and c != 0:
                print("| ", end="")
            value = board[r][c]
            print(str(value) + " ", end="")
        print()


# ---------------------------------------------------------
# END OF FILE
# ---------------------------------------------------------
