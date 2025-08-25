import tkinter as tk

from module.DataMgt import DataManager
from module.LogMgt import Logger
from module.FrameMgt import FrameManager
from module.ButtonMgt import ButtonManager


class UIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("File Assistant")
        self.center_window()
        self.logger = Logger(self.root)

        self.data_manager = DataManager(self.root, self)
        self.frame_manager = FrameManager(self.root, self)
        self.button_manager = ButtonManager(self.root, self)

    def center_window(self):
        # self.root.update_idletasks()
        window_width = self.root.winfo_reqwidth()
        window_height = self.root.winfo_reqheight()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"+{x}+{y}")



if __name__ == "__main__":
    root = tk.Tk()
    app = UIApp(root)
    root.mainloop()
