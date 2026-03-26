import tkinter as tk

class NickFrame(tk.Frame):
    def __init__(self, parent, on_nick_submit):
        super().__init__(parent)
        self.on_nick_submit = on_nick_submit
        
        # title
        title = tk.Label(self, text="Choose nickname", font=("Arial", 20, "bold"))
        title.pack(pady=(50, 30))

        # nick text field
        self.nick_entry = tk.Entry(self, font=("Arial", 14), width=25)
        self.nick_entry.pack(pady=10)
        self.nick_entry.bind("<Return>", lambda e: self._on_submit())
        
        # submit button
        self.submit_button = tk.Button(
            self,
            text="Join the game",
            font=("Arial", 12),
            command=self._on_submit,
            width=15
        )
        self.submit_button.pack(pady=10)
        
        # status label
        self.status_label = tk.Label(self, text="", font=("Arial", 10))
        self.status_label.pack(pady=10)

    def _on_submit(self):
        nick = self.nick_entry.get().strip()
        if not nick:
            self.status_label.config(text="Please enter a nickname", fg="red")
            return
        
        self.status_label.config(text="Checking...", fg="blue")
        self.on_nick_submit(nick)
        
    def set_status(self, message, is_error=False):
        self.status_label.config(text=message, fg="red" if is_error else "green")

    def focus_input(self):
        self.nick_entry.focus_set()
            