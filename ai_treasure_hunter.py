
import tkinter as tk
from tkinter import messagebox
import random
from queue import PriorityQueue

GRID_SIZE = 8
CELL_SIZE = 70
TREASURES = 5
OBSTACLES = 5
TRAPS = 3

class TreasureHunterGame:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Treasure Hunter Arena")

        self.player_score = 0
        self.ai_score = 0

        self.board = [[" " for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.player_pos = [0, 0]
        self.ai_pos = [GRID_SIZE - 1, GRID_SIZE - 1]

        self.canvas = tk.Canvas(
            root,
            width=GRID_SIZE * CELL_SIZE,
            height=GRID_SIZE * CELL_SIZE,
            bg="white"
        )
        self.canvas.pack()

        self.info = tk.Label(root, font=("Arial", 14, "bold"))
        self.info.pack()

        self.setup_board()

        root.bind("<Up>", lambda e: self.move_player(-1, 0))
        root.bind("<Down>", lambda e: self.move_player(1, 0))
        root.bind("<Left>", lambda e: self.move_player(0, -1))
        root.bind("<Right>", lambda e: self.move_player(0, 1))

        self.draw_board()

    def setup_board(self):
        self.board[0][0] = "P"
        self.board[GRID_SIZE-1][GRID_SIZE-1] = "A"

        self.place("T", TREASURES)
        self.place("X", OBSTACLES)
        self.place("#", TRAPS)

    def place(self, symbol, count):
        placed = 0
        while placed < count:
            r = random.randint(0, GRID_SIZE - 1)
            c = random.randint(0, GRID_SIZE - 1)
            if self.board[r][c] == " ":
                self.board[r][c] = symbol
                placed += 1

    def draw_board(self):
        self.canvas.delete("all")

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill="lightgray",
                    outline="white"
                )

                val = self.board[r][c]

                if val == "P":
                    self.canvas.create_oval(x1+10, y1+10, x2-10, y2-10, fill="blue")

                elif val == "A":
                    self.canvas.create_oval(x1+10, y1+10, x2-10, y2-10, fill="red")

                elif val == "T":
                    self.canvas.create_rectangle(x1+15, y1+15, x2-15, y2-15, fill="gold")

                elif val == "X":
                    self.canvas.create_rectangle(x1+5, y1+5, x2-5, y2-5, fill="black")

                elif val == "#":
                    self.canvas.create_polygon(
                        x1+35, y1+5,
                        x2-5, y2-5,
                        x1+35, y2-5,
                        fill="orange"
                    )

        self.info.config(
            text=f"Player Score: {self.player_score}    AI Score: {self.ai_score}"
        )

    def valid_move(self, r, c):
        if r < 0 or r >= GRID_SIZE or c < 0 or c >= GRID_SIZE:
            return False
        if self.board[r][c] == "X":
            return False
        return True

    def move_player(self, dr, dc):
        r, c = self.player_pos
        nr, nc = r + dr, c + dc

        if not self.valid_move(nr, nc):
            return

        target = self.board[nr][nc]

        if target == "T":
            self.player_score += 10
        elif target == "#":
            self.player_score -= 5

        self.board[r][c] = " "
        self.player_pos = [nr, nc]
        self.board[nr][nc] = "P"

        self.ai_turn()
        self.draw_board()
        self.check_game_end()

    # Best First Search
    def best_first_search(self):
        treasures = []
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.board[r][c] == "T":
                    d = abs(self.ai_pos[0]-r) + abs(self.ai_pos[1]-c)
                    treasures.append((d, (r, c)))
        if not treasures:
            return None
        treasures.sort()
        return treasures[0][1]

    # Forward Chaining
    def forward_chaining(self, target):
        r, c = target
        return self.board[r][c] == "T"

    # Minimax-inspired choice
    def minimax_decision(self, target):
        return target

    # Backward Chaining
    def backward_chaining(self, move):
        return True

    # A*
    def astar(self, start, goal):
        pq = PriorityQueue()
        pq.put((0, start))

        came = {}
        g = {start: 0}

        while not pq.empty():
            current = pq.get()[1]

            if current == goal:
                path = [current]
                while current in came:
                    current = came[current]
                    path.append(current)
                path.reverse()
                return path

            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                nr, nc = current[0]+dr, current[1]+dc

                if not self.valid_move(nr, nc):
                    continue

                nxt = (nr, nc)
                ng = g[current] + 1

                if nxt not in g or ng < g[nxt]:
                    g[nxt] = ng
                    came[nxt] = current

                    h = abs(goal[0]-nr) + abs(goal[1]-nc)
                    pq.put((ng+h, nxt))

        return [start]

    def ai_turn(self):
        target = self.best_first_search()

        if target is None:
            return

        if not self.forward_chaining(target):
            return

        target = self.minimax_decision(target)

        path = self.astar(tuple(self.ai_pos), target)

        if len(path) < 2:
            return

        move = path[1]

        if not self.backward_chaining(move):
            return

        r, c = self.ai_pos
        nr, nc = move

        target_cell = self.board[nr][nc]

        if target_cell == "T":
            self.ai_score += 10
        elif target_cell == "#":
            self.ai_score -= 5

        self.board[r][c] = " "
        self.ai_pos = [nr, nc]
        self.board[nr][nc] = "A"

    def remaining_treasures(self):
        return sum(row.count("T") for row in self.board)

    def check_game_end(self):
        if self.remaining_treasures() > 0:
            return

        if self.player_score > self.ai_score:
            result = "PLAYER WINS"
        elif self.ai_score > self.player_score:
            result = "AI WINS"
        else:
            result = "DRAW"

        messagebox.showinfo(
            "Game Over",
            f"{result}\n\nPlayer: {self.player_score}\nAI: {self.ai_score}"
        )
        self.root.destroy()

root = tk.Tk()
game = TreasureHunterGame(root)
root.mainloop()
