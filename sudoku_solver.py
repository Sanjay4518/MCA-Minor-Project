# ============================================
#  sudoku_solver.py
#  Solver + Checker + Random Puzzle Generator
#  Backtracking + MRV + LCV
# ============================================

import random
import copy

# ---------------------------------------------------------
# UTILITY: CHECK IF PLACEMENT IS VALID
# ---------------------------------------------------------
def is_valid(board, row, col, num):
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
# GET POSSIBLE VALUES FOR A CELL
# ---------------------------------------------------------
def get_possible_values(board, row, col):
    return [num for num in range(1, 10) if is_valid(board, row, col, num)]


# ---------------------------------------------------------
# MRV: SELECT CELL WITH MINIMUM REMAINING VALUES
# ---------------------------------------------------------
def select_mrv_cell(board):
    min_options = 10
    selected_cell = None

    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                options = get_possible_values(board, r, c)
                if len(options) < min_options:
                    min_options = len(options)
                    selected_cell = (r, c)

                if min_options == 1:
                    return selected_cell

    return selected_cell


# ---------------------------------------------------------
# LCV: ORDER VALUES LEAST CONSTRAINING FIRST
# ---------------------------------------------------------
def order_lcv(board, row, col):
    value_constraints = {}

    for num in get_possible_values(board, row, col):
        count = 0

        # Check impact on row and column
        for i in range(9):
            if board[row][i] == 0 and not is_valid(board, row, i, num):
                count += 1
            if board[i][col] == 0 and not is_valid(board, i, col, num):
                count += 1

        # Check impact on 3x3 box
        start_r = (row // 3) * 3
        start_c = (col // 3) * 3
        for r in range(start_r, start_r + 3):
            for c in range(start_c, start_c + 3):
                if board[r][c] == 0 and not is_valid(board, r, c, num):
                    count += 1

        value_constraints[num] = count

    return sorted(value_constraints, key=value_constraints.get)


# ---------------------------------------------------------
# BACKTRACKING SOLVER WITH MRV + LCV
# ---------------------------------------------------------
def solve_sudoku(board):
    cell = select_mrv_cell(board)
    if not cell:
        return True  # Solved

    row, col = cell

    for num in order_lcv(board, row, col):
        if is_valid(board, row, col, num):
            board[row][col] = num

            if solve_sudoku(board):
                return True

            board[row][col] = 0  # Backtrack

    return False


# ---------------------------------------------------------
# CHECK MISTAKES IN BOARD
# ---------------------------------------------------------
def find_mistakes(board):
    mistakes = []

    # Rows
    for r in range(9):
        seen = {}
        for c in range(9):
            num = board[r][c]
            if num != 0:
                if num in seen:
                    mistakes.extend([(r, c), (r, seen[num])])
                else:
                    seen[num] = c

    # Columns
    for c in range(9):
        seen = {}
        for r in range(9):
            num = board[r][c]
            if num != 0:
                if num in seen:
                    mistakes.extend([(r, c), (seen[num], c)])
                else:
                    seen[num] = r

    # Boxes
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            seen = {}
            for r in range(br, br + 3):
                for c in range(bc, bc + 3):
                    num = board[r][c]
                    if num != 0:
                        if num in seen:
                            mistakes.extend([(r, c), seen[num]])
                        else:
                            seen[num] = (r, c)

    return list(set(mistakes))


# ---------------------------------------------------------
# GENERATE FULL SOLUTION
# ---------------------------------------------------------
def generate_full_board():
    board = [[0 for _ in range(9)] for _ in range(9)]
    numbers = list(range(1, 10))

    def fill():
        cell = select_mrv_cell(board)
        if not cell:
            return True

        r, c = cell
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
# CREATE PUZZLE BY REMOVING CELLS
# ---------------------------------------------------------
def generate_puzzle(difficulty="easy"):
    full = generate_full_board()
    puzzle = copy.deepcopy(full)

    if difficulty == "easy":
        remove_count = 40
    elif difficulty == "medium":
        remove_count = 50
    else:
        remove_count = 58

    while remove_count > 0:
        r = random.randint(0, 8)
        c = random.randint(0, 8)
        if puzzle[r][c] != 0:
            puzzle[r][c] = 0
            remove_count -= 1

    return puzzle


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
def copy_board(board):
    return [row[:] for row in board]

def is_board_complete(board):
    return all(board[r][c] != 0 for r in range(9) for c in range(9))


# ---------------------------------------------------------
# END OF FILE
# ---------------------------------------------------------
