import tkinter as tk
from tkinter import messagebox
import random
import heapq
import time
import threading

#  A* Algorithm Core 

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MOVES = {
    0: [1, 3], 1: [0, 2, 4], 2: [1, 5],
    3: [0, 4, 6], 4: [1, 3, 5, 7], 5: [2, 4, 8],
    6: [3, 7], 7: [4, 6, 8], 8: [5, 7]
}


def manhattan(state):
    d = 0
    for i, v in enumerate(state):
        if v == 0:
            continue
        goal_i = GOAL.index(v)
        x1, y1 = divmod(i, 3)
        x2, y2 = divmod(goal_i, 3)
        d += abs(x1-x2)+abs(y1-y2)
    return d


def neighbors(state):
    zero = state.index(0)
    for m in MOVES[zero]:
        lst = list(state)
        lst[zero], lst[m] = lst[m], lst[zero]
        yield tuple(lst)


def reconstruct(came_from, current):
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    return path[::-1]


def a_star(start):
    open_heap = []
    heapq.heappush(open_heap, (manhattan(start), start))
    came_from = {}
    g = {start: 0}
    f = {start: manhattan(start)}
    visited = set()
    while open_heap:
        _, cur = heapq.heappop(open_heap)
        if cur == GOAL:
            return reconstruct(came_from, cur)
        visited.add(cur)
        for nb in neighbors(cur):
            tentative = g[cur]+1
            if nb in visited and tentative >= g.get(nb, float('inf')):
                continue
            if tentative < g.get(nb, float('inf')):
                came_from[nb] = cur
                g[nb] = tentative
                f[nb] = tentative+manhattan(nb)
                heapq.heappush(open_heap, (f[nb], nb))
    return None

#  Tkinter GUI


class PuzzleGUI:
    def __init__(self, root):
        self.root = root
        root.title("8 Puzzle Solver (A*)")
        self.tiles = []
        self.state = list(GOAL)
        self.path = []
        self.path_index = 0
        self.speed = 0.5
        self.total_moves = 0
        self.start_time = 0
        self.create_widgets()
        self.draw_puzzle()

    def create_widgets(self):
        frame = tk.Frame(self.root)
        frame.pack(pady=10)
        self.buttons = []
        for i in range(9):
            b = tk.Button(frame, text="", width=6, height=3,
                          font=("Arial", 18, 'bold'),
                          command=lambda i=i: self.move_tile(i))
            b.grid(row=i//3, column=i % 3, padx=5, pady=5)
            self.buttons.append(b)

        control = tk.Frame(self.root)
        control.pack(pady=10)
        tk.Button(control, text="Shuffle", command=self.shuffle).pack(
            side=tk.LEFT, padx=5)
        tk.Button(control, text="Solve (A*)",
                  command=self.solve).pack(side=tk.LEFT, padx=5)
        tk.Button(control, text="Reset", command=self.reset).pack(
            side=tk.LEFT, padx=5)

        # Step Controls
        step_frame = tk.Frame(self.root)
        step_frame.pack(pady=5)
        tk.Button(step_frame, text="◀ Prev", command=self.prev_step).pack(
            side=tk.LEFT, padx=5)
        tk.Button(step_frame, text="Next ▶", command=self.next_step).pack(
            side=tk.LEFT, padx=5)

        # Speed Slider
        slider_frame = tk.Frame(self.root)
        slider_frame.pack(pady=5)
        tk.Label(slider_frame, text="Speed (slow→fast): ").pack(side=tk.LEFT)
        self.speed_scale = tk.Scale(
            slider_frame, from_=1, to=10, orient=tk.HORIZONTAL, command=self.update_speed)
        self.speed_scale.set(5)
        self.speed_scale.pack(side=tk.LEFT)

        # Status Info
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=10)
        self.move_label = tk.Label(
            info_frame, text="Moves: 0 / 0", font=("Arial", 12))
        self.move_label.pack(side=tk.LEFT, padx=10)
        self.timer_label = tk.Label(
            info_frame, text="Time: 0.00 s", font=("Arial", 12))
        self.timer_label.pack(side=tk.LEFT, padx=10)

    def draw_puzzle(self):
        for i, v in enumerate(self.state):
            btn = self.buttons[i]
            if v == 0:
                btn.config(text="", bg="lightgray")
            else:
                btn.config(text=str(v), bg="lightblue")
        self.move_label.config(
            text=f"Moves: {self.path_index} / {self.total_moves}")

    def move_tile(self, idx):
        zero = self.state.index(0)
        if idx in MOVES[zero]:
            self.state[zero], self.state[idx] = self.state[idx], self.state[zero]
            self.draw_puzzle()
            if tuple(self.state) == GOAL:
                messagebox.showinfo("8 Puzzle", "🎉 Puzzle solved!")

    def shuffle(self):
        self.state = list(GOAL)
        for _ in range(30):
            zero = self.state.index(0)
            move = random.choice(MOVES[zero])
            self.state[zero], self.state[move] = self.state[move], self.state[zero]
        self.path = []
        self.path_index = 0
        self.total_moves = 0
        self.draw_puzzle()

    def reset(self):
        self.state = list(GOAL)
        self.path = []
        self.path_index = 0
        self.total_moves = 0
        self.draw_puzzle()
        self.timer_label.config(text="Time: 0.00 s")

    def update_speed(self, val):
        self.speed = 1.1 - (int(val) / 10)

    def solve(self):
        start = tuple(self.state)
        if not is_solvable(start):
            messagebox.showwarning(
                "8 Puzzle", "This configuration is not solvable!")
            return
        messagebox.showinfo("8 Puzzle", "Solving using A*... Please wait.")
        thread = threading.Thread(target=self.run_solver, args=(start,))
        thread.start()

    def run_solver(self, start):
        self.start_time = time.time()
        path = a_star(start)
        elapsed = time.time() - self.start_time
        if not path:
            messagebox.showerror("8 Puzzle", "No solution found!")
            return
        self.path = path
        self.total_moves = len(path)-1
        self.path_index = 0
        self.timer_label.config(text=f"Time: {elapsed:.2f} s")

        for state in path:
            self.state = list(state)
            self.draw_puzzle()
            time.sleep(self.speed)
        messagebox.showinfo(
            "8 Puzzle", "✅ Solved in {} moves".format(len(path)-1))

    def next_step(self):
        if not self.path:
            start = tuple(self.state)
            self.path = a_star(start)
            if not self.path:
                messagebox.showerror("8 Puzzle", "No solution found!")
                return
            self.path_index = 0
            self.total_moves = len(self.path)-1
        if self.path_index < len(self.path)-1:
            self.path_index += 1
            self.state = list(self.path[self.path_index])
            self.draw_puzzle()

    def prev_step(self):
        if self.path and self.path_index > 0:
            self.path_index -= 1
            self.state = list(self.path[self.path_index])
            self.draw_puzzle()

# ---------- Solvability Check ----------


def is_solvable(state):
    inv_count = 0
    s = [x for x in state if x != 0]
    for i in range(len(s)):
        for j in range(i+1, len(s)):
            if s[i] > s[j]:
                inv_count += 1
    return inv_count % 2 == 0


# ---------- Run GUI ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = PuzzleGUI(root)
    root.mainloop()
