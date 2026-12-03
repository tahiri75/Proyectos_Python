import copy
import random
import tkinter as tk

# Tablero inicial mostrado al abrir la aplicación
sudoku_board = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 0, 9],
]


# find an empty space in the board
def find_empty(board):
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] == 0:
                return (i, j)  # row, col
    return None


# check if a number can be placed in a position
def is_valid(board, num, pos):
    # Check row
    for i in range(len(board[0])):
        if board[pos[0]][i] == num and pos[1] != i:
            return False

    # Check column
    for i in range(len(board)):
        if board[i][pos[1]] == num and pos[0] != i:
            return False

    # Check 3x3 box
    box_row = pos[0] // 3
    box_col = pos[1] // 3
    for i in range(box_row * 3, box_row * 3 + 3):
        for j in range(box_col * 3, box_col * 3 + 3):
            if board[i][j] == num and (i, j) != pos:
                return False

    return True


# solve the sudoku board using backtracking
def solve_sudoku(board):
    empty = find_empty(board)
    if not empty:
        return True  # Solved
    row, col = empty

    for num in range(1, 10):
        if is_valid(board, num, (row, col)):
            board[row][col] = num

            if solve_sudoku(board):
                return True

            board[row][col] = 0  # Reset and backtrack

    return False


# print the sudoku board
def print_board(board):
    for i in range(len(board)):
        if i % 3 == 0 and i != 0:
            print("----------------------")
        for j in range(len(board[0])):
            if j % 3 == 0 and j != 0:
                print("| ", end="")
            print(board[i][j], end=" ")
        print()


def launch_gui():
    global sudoku_board

    root = tk.Tk()
    root.title("Sudoku")
    root.resizable(False, False)
    root.geometry("600x600")

    title = tk.Label(root, text="Sudoku", font=("Arial", 24, "bold"), pady=8)
    title.pack()

    grid_frame = tk.Frame(root, width=486, height=486, padx=0, pady=0)
    grid_frame.pack_propagate(False)
    grid_frame.pack()

    entries = {}

    def background_for(row, col):
        box = (row // 3 + col // 3) % 2
        return "#f1f5f9" if box == 0 else "#e2e8f0"

    for row in range(9):
        for col in range(9):
            value = sudoku_board[row][col]
            entry = tk.Entry(
                grid_frame,
                width=2,
                font=("Arial", 40, "bold"),
                justify="center",
                relief="solid",
                borderwidth=1,
                bg=background_for(row, col),
                fg="#111827",
            )

            padx = (1, 6) if col in (2, 5) else (1, 1)
            pady = (1, 6) if row in (2, 5) else (1, 1)
            entry.grid(
                row=row,
                column=col,
                padx=padx,
                pady=pady,
                ipadx=12,
                ipady=11,
                sticky="nsew",
            )

            if value != 0:
                entry.insert(0, str(value))
                entry.config(
                    state="readonly",
                    readonlybackground="#475569",
                    fg="#ffffff",
                )

            entries[(row, col)] = entry

    status = tk.Label(root, text="Completa el sudoku", font=("Arial", 11), pady=4)
    status.pack()

    def read_user_board():
        board = copy.deepcopy(sudoku_board)
        for (row, col), entry in entries.items():
            if sudoku_board[row][col] == 0:
                text = entry.get().strip()
                board[row][col] = int(text) if text.isdigit() else 0
        return board

    def update_validation(event=None):
        board = read_user_board()
        has_conflict = False

        for (row, col), entry in entries.items():
            if sudoku_board[row][col] != 0:
                continue

            value = board[row][col]
            if value != 0:
                board[row][col] = 0
                valid = is_valid(board, value, (row, col))
                board[row][col] = value
                if not valid:
                    entry.config(bg="#fecaca")
                    has_conflict = True
                else:
                    entry.config(bg=background_for(row, col))
            else:
                entry.config(bg=background_for(row, col))

        if has_conflict:
            status.config(
                text="Hay números repetidos en una fila, columna o bloque", fg="#b91c1c"
            )
        elif not find_empty(board):
            status.config(text="¡Sudoku completado correctamente!", fg="#166534")
        else:
            status.config(text="Completa el sudoku", fg="#374151")

    def on_keypress(row, col, event):
        entry = entries[(row, col)]
        text = entry.get()

        if len(text) > 1:
            entry.delete(0, tk.END)
            entry.insert(0, text[-1])
        elif text and text not in "123456789":
            entry.delete(0, tk.END)

        root.after_idle(update_validation)

    for (row, col), entry in entries.items():
        if sudoku_board[row][col] == 0:
            entry.bind(
                "<KeyRelease>", lambda event, r=row, c=col: on_keypress(r, c, event)
            )

    def show_solution():
        solution = copy.deepcopy(sudoku_board)
        if not solve_sudoku(solution):
            status.config(text="El sudoku no tiene solución", fg="#b91c1c")
            return

        for row in range(9):
            for col in range(9):
                entry = entries[(row, col)]
                entry.config(state="normal")
                entry.delete(0, tk.END)
                entry.insert(0, str(solution[row][col]))

                if sudoku_board[row][col] == 0:
                    entry.config(
                        readonlybackground=background_for(row, col),
                        bg="#bbf7d0",
                        fg="#166534",
                    )
                else:
                    entry.config(
                        state="readonly",
                        readonlybackground="#475569",
                        fg="#ffffff",
                    )

        status.config(text="Solución mostrada", fg="#166534")

    def reset_board():
        for (row, col), entry in entries.items():
            entry.config(state="normal", bg=background_for(row, col), fg="#111827")
            entry.delete(0, tk.END)

            if sudoku_board[row][col] != 0:
                entry.insert(0, str(sudoku_board[row][col]))
                entry.config(
                    state="readonly",
                    readonlybackground="#475569",
                    fg="#ffffff",
                )

        status.config(text="Completa el sudoku", fg="#374151")

    def new_sudoku():
        global sudoku_board
        sudoku_board = generate_sudoku()

        for (row, col), entry in entries.items():
            entry.config(
                state="normal",
                bg=background_for(row, col),
                fg="#111827",
            )
            entry.delete(0, tk.END)

            value = sudoku_board[row][col]
            if value != 0:
                entry.insert(0, str(value))
                entry.config(
                    state="readonly",
                    readonlybackground="#475569",
                    fg="#ffffff",
                )

        status.config(text="Nuevo sudoku generado", fg="#374151")

    buttons = tk.Frame(root, pady=10)
    buttons.pack()

    solve_button = tk.Button(
        buttons,
        text="Mostrar solución",
        command=show_solution,
        font=("Arial", 12, "bold"),
        bg="#2563eb",
        fg="white",
        activebackground="#1d4ed8",
        padx=12,
        pady=6,
    )
    solve_button.pack(side="left", padx=6)

    reset_button = tk.Button(
        buttons,
        text="Reiniciar",
        command=reset_board,
        font=("Arial", 12),
        padx=12,
        pady=6,
    )
    reset_button.pack(side="left", padx=6)

    new_button = tk.Button(
        buttons,
        text="Nuevo sudoku",
        command=new_sudoku,
        font=("Arial", 12),
        bg="#16a34a",
        fg="white",
        activebackground="#15803d",
        padx=12,
        pady=6,
    )
    new_button.pack(side="left", padx=6)

    root.mainloop()


def shuffled(values):
    values = list(values)
    random.shuffle(values)
    return values


def generate_sudoku(empty_cells=45):
    base = 3
    side = base * base

    pattern = lambda row, col: (base * (row % base) + row // base + col) % side
    bands = shuffled(range(base))
    stacks = shuffled(range(base))
    rows = [band * base + row for band in bands for row in shuffled(range(base))]
    cols = [stack * base + col for stack in stacks for col in shuffled(range(base))]
    nums = shuffled(range(1, side + 1))

    board = [[nums[pattern(row, col)] for col in cols] for row in rows]

    positions = [(row, col) for row in range(side) for col in range(side)]
    random.shuffle(positions)

    for row, col in positions[:empty_cells]:
        board[row][col] = 0

    return board


if __name__ == "__main__":
    launch_gui()
