import tkinter as tk

class GameFrame(tk.Frame):
    def __init__(self, parent, on_word_submit, on_disconnect):
        super().__init__(parent)
        self.on_word_submit = on_word_submit
        self.on_disconnect = on_disconnect

        # upper bar (timer, info, disconnect button)
        top_bar = tk.Frame(self)
        top_bar.pack(fill="x", padx=20, pady=10)

        self.timer_label = tk.Label(top_bar, text="3:00", font=("Arial", 24, "bold"))
        self.timer_label.pack(side="left")

        self.info_label = tk.Label(top_bar, text="", font=("Arial", 12))
        self.info_label.pack(side="left", padx=20)

        disconnect_btn = tk.Button(top_bar, text="Exit", command=self.on_disconnect)
        disconnect_btn.pack(side="right")

        # letters
        letters_frame = tk.LabelFrame(self, text="Letters", font=("Arial", 12))
        letters_frame.pack(fill="x", padx=20, pady=10)

        self.letters_label = tk.Label(letters_frame, text="A B C D E F G H", font=("Arial", 28, "bold"), pady=20)
        self.letters_label.pack()

        # word input
        input_frame = tk.LabelFrame(self, text="Word input", font=("Arial", 12))
        input_frame.pack(fill="x", padx=20, pady=10)

        input_row = tk.Frame(input_frame)
        input_row.pack(pady=10)

        self.word_entry = tk.Entry(input_row, font=("Arial", 16), width=20)
        self.word_entry.pack(side="left", padx=5)
        self.word_entry.bind("<Return>", lambda e: self._on_submit())

        submit_button = tk.Button(input_row, text="Submit", font=("Arial", 12), command=self._on_submit)
        submit_button.pack(side="left", padx=5)

        # feedback label
        self.feedback_label = tk.Label(input_frame, text="", font=("Arial", 11))
        self.feedback_label.pack(pady=5)

        # bottom (words list, ranking list)
        bottom = tk.Frame(self)
        bottom.pack(fill="both", expand=True, padx=20, pady=10)

        # word list
        word_frame = tk.LabelFrame(bottom, text="Words", font=("Arial", 12))
        word_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.words_listbox = tk.Listbox(word_frame, font=("Arial", 11), height=10)
        self.words_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        # ranking list
        ranking_frame = tk.LabelFrame(bottom, text="Ranking", font=("Arial", 12))
        ranking_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        self.ranking_listbox = tk.Listbox(ranking_frame, font=("Arial", 11), height=10)
        self.ranking_listbox.pack(fill="both", expand=True, padx=5, pady=5)

    def _on_submit(self):
        word = self.word_entry.get().strip().upper()
        if word:
            self.on_word_submit(word)
            self.word_entry.delete(0, "end")

    def update_letters(self, letters: list):
        self.letters_label.config(text="  ".join(letters))

    def update_timer(self, seconds: int):
        minutes = seconds // 60
        secs = seconds % 60
        self.timer_label.config(text=f"{minutes}:{secs:02d}")

        # change color of timer
        if seconds <= 30:
            self.timer_label.config(fg="red")
        elif seconds <= 60:
            self.timer_label.config(fg="orange")
        else:
            self.timer_label.config(fg="black")

    def update_info(self, nick: str, score: int):
        self.info_label.config(text=f"Player: {nick}  |  Score: {score}")
    
    def update_words(self, words: list):
        self.words_listbox.delete(0, "end")
        for word in words:
            self.words_listbox.insert("end", f"{word} (+{len(word)})")

    def update_ranking(self, ranking: list, my_nick: str):
        self.ranking_listbox.delete(0, "end")
        for i, player in enumerate(ranking, 1):
            nick = player.get("nick", "?")
            score = player.get("score", 0)
            marker = " ◀" if nick == my_nick else ""
            self.ranking_listbox.insert("end", f"{i}. {nick}: {score} pkt{marker}")

    def show_feedback(self, message: str, is_success: bool):
        self.feedback_label.config(
            text=message,
            fg="green" if is_success else "red"
        )
        # clear after 5 seconds
        self.after(5000, lambda: self.feedback_label.config(text=""))

    def focus_input(self):
        self.word_entry.focus_set()
