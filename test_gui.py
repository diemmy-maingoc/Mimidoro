import customtkinter as ctk

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class TestApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Mimidoro GUI Test")
        self.geometry("400x400")

        self.label = ctk.CTkLabel(
            self,
            text="Hello Mimidoro! 🐱🍅",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.label.pack(pady=30)

        self.button = ctk.CTkButton(
            self,
            text="Click Me!",
            command=lambda: print("Button works!")
        )
        self.button.pack(pady=20)

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.tabs.add("Timer")
        self.tabs.add("Settings")


if __name__ == "__main__":
    app = TestApp()
    app.mainloop()