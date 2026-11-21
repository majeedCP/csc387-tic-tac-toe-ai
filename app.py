"""Offline Tkinter GUI. Run: python app.py"""
import tkinter as tk
from engine import outcome, turn
from session import Session, winning_cells

# Saudi-inspired palette. Decoration is restrained so the board stays readable.
GREEN = "#124936"
DEEP = "#0B3025"
IVORY = "#FAF6EC"
SAND = "#E6DCC5"
GOLD = "#B69654"
INK = "#243D32"

class Game:
    def __init__(self, root):
        self.root = root
        self.session = Session()
        root.title("Tic Tac Toe AI")
        root.resizable(False, False)
        root.configure(bg=IVORY)
        self.human = tk.StringVar(value="X")
        self.status = tk.StringVar()
        header = tk.Canvas(root, width=560, height=140, bg=GREEN, highlightthickness=0)
        header.pack(fill="x")
        # Repeated triangles and diamonds reference Najdi geometric decoration.
        for x in range(18, 560, 32):
            header.create_line(x, 120, x+12, 108, x+24, 120, fill=GOLD, width=1)
            header.create_polygon(x+8, 128, x+12, 124, x+16, 128, x+12, 132,
                                  outline=GOLD, fill="", width=1)
        header.create_text(280, 15, text="Tic Tac Toe AI", anchor="n", fill=IVORY,
                           font=("Segoe UI", 32, "bold"))
        header.create_text(280, 78, text="A classic game. A thoughtful opponent.",
                           anchor="n", fill="#E1E8DC", font=("Segoe UI", 11, "bold"))
        frame = tk.Frame(root, bg=IVORY, padx=32, pady=16)
        frame.pack(fill="both")
        tk.Label(frame, text="CHOOSE YOUR SIDE", bg=IVORY, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        controls = tk.Frame(frame, bg=IVORY)
        controls.pack(fill="x", pady=(10, 20))
        self.side_buttons = {}
        self.side_frames = {}
        for mark in ("X", "O"):
            # A real frame border remains visible on all Tk button themes.
            border = tk.Frame(controls, bg=GREEN, padx=2, pady=2)
            border.pack(side="left", padx=(0, 10))
            button = tk.Button(border, text=f"Play {mark}", width=9, pady=8,
                               relief="flat", bd=0, font=("Segoe UI", 11, "bold"),
                               highlightthickness=2, highlightbackground=GREEN,
                               highlightcolor=GOLD, cursor="hand2",
                               command=lambda m=mark: self.choose_side(m))
            button.pack()
            self.side_buttons[mark] = button
            self.side_frames[mark] = border
        restart_border = tk.Frame(controls, bg=GREEN, padx=2, pady=2)
        restart_border.pack(side="right")
        tk.Button(restart_border, text="New game", command=self.reset, bg=IVORY, fg=GREEN,
                  activebackground=SAND, activeforeground=DEEP, relief="flat", bd=0,
                  font=("Segoe UI", 11, "bold"), padx=16, pady=8,
                  highlightthickness=2, highlightbackground=SAND,
                  highlightcolor=GREEN, cursor="hand2").pack()
        self.score_text = tk.StringVar()
        tk.Label(frame, textvariable=self.score_text, bg=IVORY, fg=GREEN,
                 font=("Segoe UI", 12, "bold"), pady=9).pack(fill="x")
        board_frame = tk.Frame(frame, bg=SAND, padx=3, pady=3)
        board_frame.pack()
        self.buttons = []
        for i in range(9):
            button = tk.Button(board_frame, text="", width=4, height=1,
                               padx=12, pady=8, relief="flat", bd=0,
                               bg="#FFFDF8", fg=GREEN,
                               activebackground="#EFE6D1", activeforeground=DEEP,
                               disabledforeground=GREEN,
                               highlightthickness=2, highlightbackground=IVORY,
                               highlightcolor=GOLD, cursor="hand2",
                               font=("Segoe UI", 28, "bold"),
                               command=lambda index=i: self.click(index))
            button.grid(row=i//3, column=i%3, padx=3, pady=3)
            self.buttons.append(button)
        tk.Label(frame, textvariable=self.status, bg=IVORY, fg=GREEN,
                 font=("Segoe UI", 13, "bold"), pady=10).pack()
        actions = tk.Frame(frame, bg=IVORY)
        actions.pack(fill="x", pady=(0, 8))
        why_border = tk.Frame(actions, bg=GREEN, padx=2, pady=2)
        why_border.pack(side="left")
        self.why_button = tk.Button(why_border, text="Why this move?", command=self.show_explanation,
                                    bg=IVORY, fg=GREEN, disabledforeground="#6A756C",
                                    activebackground=SAND, relief="flat", bd=0,
                                    font=("Segoe UI", 10, "bold"), padx=12, pady=6)
        self.why_button.pack()
        reset_border = tk.Frame(actions, bg=GREEN, padx=2, pady=2)
        reset_border.pack(side="right")
        tk.Button(reset_border, text="Reset scores", command=self.reset_scores,
                  bg=IVORY, fg=GREEN, activebackground=SAND, relief="flat", bd=0,
                  font=("Segoe UI", 10), padx=12, pady=6).pack()
        self.explanation = tk.StringVar()
        tk.Label(frame, textvariable=self.explanation, bg=IVORY, fg=INK,
                 wraplength=480, justify="left", anchor="nw", height=4,
                 font=("Segoe UI", 10)).pack(fill="x")
        tk.Frame(frame, bg=SAND, height=1).pack(fill="x")
        tk.Label(frame, text="X starts  ·  Three in a row wins", bg=IVORY, fg=INK,
                 font=("Segoe UI", 10), pady=12).pack()
        tk.Label(frame, text="FULL-DEPTH MINIMAX  /  OFFLINE  /  NO DATA COLLECTION",
                 bg=IVORY, fg="#57665A", font=("Segoe UI", 8)).pack()
        self.reset()

    @property
    def board(self):
        return self.session.board

    def show_explanation(self):
        move = self.session.last_ai_move
        self.explanation.set("Last AI move: " + move.text if move else
                             "Play a round to see the AI's last move explanation.")

    def reset_scores(self):
        self.session.reset_scores()
        self.refresh()

    def choose_side(self, mark):
        self.human.set(mark)
        self.reset()

    def reset(self):
        # Cancel an AI callback before resetting or switching sides.
        if getattr(self, "pending", None):
            self.root.after_cancel(self.pending)
        self.pending = None
        self.session.new_game(self.human.get())
        self.explanation.set("After an AI move, select Why this move? for its evaluated result.")
        for mark, button in self.side_buttons.items():
            selected = mark == self.human.get()
            self.side_frames[mark].configure(bg=GOLD if selected else GREEN)
            button.configure(bg=GREEN if selected else SAND,
                             fg=IVORY if selected else GREEN,
                             activebackground=DEEP if selected else "#D6C9AB",
                             activeforeground=IVORY if selected else GREEN)
        self.refresh()

    def click(self, index):
        if outcome(self.board) or turn(self.board) != self.human.get() or self.board[index]:
            return
        self.session.human_move(index)
        self.refresh()

    def ai_move(self):
        self.pending = None
        self.session.ai_move()
        self.explanation.set("The AI moved. Select Why this move? to see the reason.")
        self.refresh()

    def refresh(self):
        result = outcome(self.board)
        cells = winning_cells(self.board)
        scores = self.session.scores
        self.score_text.set(f"You  {scores['human']}     |     AI  {scores['ai']}     |     Draws  {scores['draw']}")
        self.why_button.configure(state="normal" if self.session.last_ai_move else "disabled")
        human_turn = turn(self.board) == self.human.get()
        for i, button in enumerate(self.buttons):
            button.configure(text=self.board[i],
                             bg=GREEN if i in cells else "#F0E8D5" if self.board[i] else "#FFFDF8",
                             disabledforeground=IVORY if i in cells else GREEN if self.board[i] == "X" else "#795B24",
                             state="normal" if not result and human_turn and not self.board[i] else "disabled")
        if result:
            self.status.set("Draw - round finished" if result == "draw" else
                            f"You win ({result}) - round finished" if result == self.human.get() else
                            f"AI wins ({result}) - round finished")
        elif human_turn:
            self.status.set(f"Your turn ({self.human.get()})")
        else:
            self.status.set("AI is choosing a move...")
            if not self.pending:
                self.pending = self.root.after(180, self.ai_move)

if __name__ == "__main__":
    window = tk.Tk()
    Game(window)
    window.mainloop()
