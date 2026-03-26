import tkinter as tk

class ConnectionFrame(tk.Frame):

    def __init__(self, parent, on_connect):
        super().__init__(parent)
        self.on_connect = on_connect

        # title
        title = tk.Label(self, text="Anagram Master", font=("Arial", 24, "bold"))
        title.pack(pady=(50, 30))

        # form
        form = tk.Frame(self)
        form.pack()

        # host
        tk.Label(form, text="Host:", font=("Arial", 12)).grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.host_entry = tk.Entry(form, font=("Arial", 12), width=20)
        self.host_entry.grid(row=0, column=1, pady=5, padx=5)
        self.host_entry.insert(0, "localhost")

        # port
        tk.Label(form, text="Port:", font=("Arial", 12)).grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.port_entry = tk.Entry(form, font=("Arial", 12), width=20)
        self.port_entry.grid(row=1, column=1, pady=5, padx=5)
        self.port_entry.insert(0, "12345")

        # connect button
        self.connect_button = tk.Button(
            self,
            text="Connect",
            font=("Arial", 12),
            command=self._on_connect_click,
            width=15
        )        
        self.connect_button.pack(pady=20)
        
        # status label
        self.status_label = tk.Label(self, text="", font=("Arial", 10), fg="gray")
        self.status_label.pack()
        
    def _on_connect_click(self):
        host = self.host_entry.get().strip() or "localhost"
        try:
            port = int(self.port_entry.get().strip() or "12345")
        except ValueError:
            self.status_label.config(text="Error: port must be a number!", fg="red")
            return
        
        self.status_label.config(text="Connecting...", fg="blue")
        self.update()
        
        self.on_connect(host, port)

    def set_status(self, message, is_error=False):
        self.status_label.config(text=message, fg="red" if is_error else "green")