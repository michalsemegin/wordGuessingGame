import tkinter as tk
from tkinter import messagebox
from network import NetworkClient
from frames import ConnectionFrame, NickFrame, GameFrame

class AnagramApp:

    def __init__(self):
        # main window
        self.root = tk.Tk()
        self.root.title("Mistrz Anagramow")
        self.root.geometry("700x550")
        self.root.minsize(600, 450)
        
        # network client
        self.network = NetworkClient()
        
        # game state
        self.nick = ""
        self.score = 0
        self.letters = []
        self.time_left = 0
        self.guessed_words = []
        self.ranking = []
        self.timer_running = False # local timer
        self.last_submitted_word = "" # for feedback

        # container for frames
        container = tk.Frame(self.root)
        container.pack(fill="both", expand=True)

        # grid config
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # frames
        self.connection_frame = ConnectionFrame(container, on_connect=self._handle_connect)
        self.connection_frame.grid(row=0, column=0, sticky="nsew")
        
        self.nick_frame = NickFrame(container, on_nick_submit=self._handle_nick_submit)
        self.nick_frame.grid(row=0, column=0, sticky="nsew")
        
        self.game_frame = GameFrame(
            container,
            on_word_submit=self._handle_word_submit,
            on_disconnect=self._handle_disconnect
        )
        self.game_frame.grid(row=0, column=0, sticky="nsew")

        # show first frame
        self._show_frame(self.connection_frame)

        # handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _show_frame(self, frame):
        frame.tkraise()

    # =========================================================================
    # USER ACTIONS
    # =========================================================================
    def _handle_connect(self, host: str, port: int):
        success, message = self.network.connect(host, port)

        if success:
            self.connection_frame.set_status("Connected", is_error=False)
            self._show_frame(self.nick_frame)
            self.nick_frame.focus_input() # focus on nick input

            self._start_polling()
        else:
            self.connection_frame.set_status(message, is_error=True)
    
    def _handle_nick_submit(self, nick: str):
        self.nick = nick
        self.network.nick_request(nick)

    def _handle_word_submit(self, word: str):
        self.last_submitted_word = word
        self.network.send_word(word)

    def _handle_disconnect(self):
        self.network.disconnect()
        self._reset_state()
        self._show_frame(self.connection_frame)

    def _reset_state(self):
        self.nick = ""
        self.score = 0
        self.letters = []
        self.time_left = 0
        self.guessed_words = []
        self.ranking = []
        self.timer_running = False
        self.last_submitted_word = ""

    # =========================================================================
    # POLLING MESSAGES
    # =========================================================================
    def _start_polling(self):
        self._poll_messages()
    
    def _poll_messages(self):
        if not self.network.connected:
            return
        
        messages = self.network.poll()
        for msg in messages:
            self._handle_message(msg)
        
        self.root.after(100, self._poll_messages)

    def _start_timer(self):
        self.timer_running = True
        self._tick_timer()

    def _tick_timer(self):
        if not self.timer_running:
            return

        if self.time_left > 0:
            self.time_left -= 1
            self.game_frame.update_timer(self.time_left)
            self.root.after(1000, self._tick_timer)
        else:
            self.timer_running = False

    # =========================================================================
    # MESSAGE HANDLING
    # =========================================================================
    def _handle_message(self, msg: dict):
        msg_type = msg.get("type", "")
    
        # disconnect message
        if msg_type == "disconnected":
            messagebox.showwarning("Disconnected", "You have been disconnected from the server.")
            self._handle_disconnect()
            return

        # nick response
        if msg_type == "nick_response":
            response = msg.get("response", "")
            if response == "free":
                self.nick_frame.set_status("Nick is free", is_error=False)

                self.network.game_request()
            elif response == "taken":
                self.nick_frame.set_status("Nick is taken", is_error=True)

        # allow_join message
        if msg_type == "allow_join":
            pass # wait for game_state

        # reject_join - round is ending, wait for next round
        if msg_type == "reject_join":
            time_left = msg.get("time_left", 0)
            self.nick_frame.set_status(f"Round ending in {time_left}s. Wait for next round...", is_error=True)

        # game_state message (after join or update)
        if msg_type == "game_state":
            self._update_game_state(msg)
            self._show_frame(self.game_frame)
            self.game_frame.focus_input() # focus on word input

            # start timer
            if not self.timer_running:
                self._start_timer()

        # word_response message
        if msg_type == "new_word_response":
            response = msg.get("response", "")
            word = self.last_submitted_word
            points = len(word)

            if response == "correct_word":
                self.game_frame.show_feedback(f"Correct! +{points} points", is_success=True)
            elif response == "wrong_word":
                self.game_frame.show_feedback("Word is not in the dictionary", is_success=False)
            elif response == "word_taken":
                self.game_frame.show_feedback("Word already guessed", is_success=False)
            elif response == "invalid_word":
                self.game_frame.show_feedback("Wrong word", is_success=False)
            elif response == "round_not_active":
                self.game_frame.show_feedback("Round ended! Wait for new round...", is_success=False)

        # ranking update
        if msg_type == "ranking_update":
            self.ranking = msg.get("ranking", [])
            self._update_score()
            self.game_frame.update_ranking(self.ranking, self.nick)

        # guessed words update
        if msg_type == "guessed_words":
            self.guessed_words = msg.get("guessed_words", [])
            self.game_frame.update_words(self.guessed_words)

        # new round
        if msg_type == "new_round":
            self.letters = msg.get("letters", [])
            self.time_left = msg.get("time_left", 180)
            self.game_frame.update_letters(self.letters)
            self.game_frame.update_timer(self.time_left)
            self.game_frame.update_words([])

            self._start_timer()
        
        # end game
        if msg_type == "round_over":
            self.timer_running = False
            self.time_left = 0
            self.game_frame.update_timer(0)
            
    def _update_game_state(self, msg: dict):
        self.letters = msg.get("letters", [])
        self.time_left = msg.get("time_left", 0)
        self.guessed_words = msg.get("guessed_words", [])
        self.ranking = msg.get("ranking", [])

        self._update_score()

        self.game_frame.update_letters(self.letters)
        self.game_frame.update_timer(self.time_left)
        self.game_frame.update_words(self.guessed_words)
        self.game_frame.update_ranking(self.ranking, self.nick)
        self.game_frame.update_info(self.nick, self.score)

    def _update_score(self):
        for player in self.ranking:
            if player.get("nick", "") == self.nick:
                self.score = player.get("score", 0)
                break
        self.game_frame.update_info(self.nick, self.score)

    def _on_close(self):
        self.network.disconnect()
        self.root.destroy()

    def run(self):
        self.root.mainloop()
        