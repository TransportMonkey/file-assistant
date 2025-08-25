import tkinter as tk

class PlaceholderEntry(tk.Entry):
    """自定义带提示词的输入框"""
    def __init__(self, app=None, master=None, placeholder="", color="gray", **kwargs):
        super().__init__(master, **kwargs)
        self.placeholder = placeholder
        self.placeholder_color = color
        self.default_fg_color = self["fg"]
        self.parent = app
        self.insert(0, self.placeholder)
        self.config(fg=self.placeholder_color)
        self.bind("<FocusIn>", self.on_focus_in)
        self.bind("<FocusOut>", self.on_focus_out)

    def on_focus_in(self, event):
        """输入框获得焦点时清除提示词"""
        if self.get() == self.placeholder:
            self.delete(0, tk.END)
            self.config(fg=self.default_fg_color)

    def on_focus_out(self, event):
        """输入框失去焦点时恢复提示词或根据复选框状态调整文字颜色"""
        if not self.get().strip():  # 如果输入框为空
            self.delete(0, tk.END)
            self.insert(0, self.placeholder)
            self.config(fg=self.placeholder_color)  # 恢复占位符颜色
        else:
            # 检查复选框状态
            if self.parent and hasattr(self.parent, "frames_data"):
                # 遍历 frames_data 找到当前输入框对应的复选框
                self.set_show()

    def set_show(self):
        for frame, data in self.parent.frames_data.items():
            try:
                if data.get("entry") == self:  # 找到对应的输入框
                    chk_var = data.get("chk")
                    if chk_var and not chk_var.get():  # 如果复选框未勾选
                        self.config(fg="gray")  # 设置文字颜色为灰色
                    else:
                        self.config(fg=self.default_fg_color)  # 恢复默认颜色
                    break
            except Exception as e:
                self.logger.debug(f"非异常 {e}")
