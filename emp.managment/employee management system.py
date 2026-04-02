import tkinter as tk
from tkinter import ttk
from db import Database
from views.auth import LoginFrame, RegisterFrame
from views.dashboard import DashboardFrame


class App(tk.Tk):
	def __init__(self) -> None:
		super().__init__()
		self.title("Employee Management System")
		self.geometry("900x600")
		self.resizable(width=True, height=True)

		self.database = Database("ems.db")
		self.database.initialize()

		self._container = ttk.Frame(self)
		self._container.pack(fill=tk.BOTH, expand=True)

		self.current_user_id: int | None = None

		self.frames: dict[str, tk.Frame] = {}
		for F in (LoginFrame, RegisterFrame, DashboardFrame):
			frame = F(parent=self._container, controller=self)
			self.frames[F.__name__] = frame
			frame.grid(row=0, column=0, sticky="nsew")

		self.show_frame("LoginFrame")

	def show_frame(self, name: str) -> None:
		frame = self.frames[name]
		if hasattr(frame, "on_show"):
			try:
				frame.on_show()
			except Exception:
				pass
		frame.tkraise()

	def login_success(self, user_id: int) -> None:
		self.current_user_id = user_id
		self.show_frame("DashboardFrame")

	def logout(self) -> None:
		self.current_user_id = None
		self.show_frame("LoginFrame")


if __name__ == "__main__":
	app = App()
	app.mainloop()
