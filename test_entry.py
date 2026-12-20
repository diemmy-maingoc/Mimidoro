import customtkinter as ctk

ctk.set_appearance_mode("Light")


class TestEntry(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Mimidoro Entry Test")
        self.geometry("400x250")

        self.entry = ctk.CTkEntry(
            self,
            width=250,
            placeholder_text="Enter a task..."
        )
        self.entry.pack(pady=30)

        self.button = ctk.CTkButton(
            self,
            text="Add Task",
            command=self.show_task
        )
        self.button.pack(pady=10)

    def show_task(self):

        task = self.entry.get()

        print("Entered task:", repr(task))


if __name__ == "__main__":
    app = TestEntry()
    app.mainloop()