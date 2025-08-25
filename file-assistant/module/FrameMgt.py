# from module.EditEntryMgt import PlaceholderEntry
if __name__ == '__main__':
    from EditEntryMgt import PlaceholderEntry
else:
    from module.EditEntryMgt import PlaceholderEntry
import tkinter as tk
import re
from tkinter import ttk
from module.ResultMgt import SearchResult
from tkinter import messagebox



class FrameManager:
    """框架管理类：负责创建和管理输入框及其控件"""
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.logger = self.app.logger
        self.frames_data = {}
        self.chk_var_top = None
        # self.entry_pull = None
        self.table_table_ret = None
        self.table_path_ret = None
        self.bottom_frame = None
        self.ret = None

        self.create_ui()
        # self.handle_dropdown_change()
            
    def create_ui(self):
        # 主 Frame 容器
        main_frame = tk.Frame(self.parent)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 左侧 Frame
        left_frame = tk.Frame(main_frame, relief=tk.GROOVE, borderwidth=2, width=100)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0,0), pady=(10,15))  # 修改 sticky
        
        # 中间 Frame
        center_frame = tk.Frame(main_frame, relief=tk.GROOVE, borderwidth=2)
        center_frame.grid(row=0, column=1, sticky="nsew", padx=(0,0),pady=(5,10))
        
        # 右侧 Frame
        right_frame = tk.Frame(main_frame, relief=tk.GROOVE, borderwidth=2)
        right_frame.grid(row=0, column=2, sticky="nsew", padx=(0, 0),pady=(10,15))  # 修改 sticky
        
        # 底部 Frame
        self.bottom_frame = tk.Frame(main_frame, relief=tk.GROOVE, borderwidth=2)
        self.bottom_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(10, 0))  # 修改 columnspan
        
        # 设置列权重（中间列扩展）
        main_frame.columnconfigure(1, weight=1)  
        main_frame.rowconfigure(0, weight=1)     # 允许顶部行扩展
        main_frame.rowconfigure(1, weight=0)     # 底部行固定高度
        
        # 创建布局
        self.create_left_layout(left_frame)
        self.create_center_layout(center_frame)
        self.create_right_layout(right_frame)
        self.create_bottom_layout(self.bottom_frame)
        
        self.parent.resizable(False, False)


    def create_bottom_layout(self, parent):
        self.ret = SearchResult(self.parent, self.app,parent)
        self.ret.create_table_table_ret()
        self.ret.create_table_path_ret()
    

    def create_right_layout(self, parent):
        # 每一行包含：复选框、输入框、粘贴按钮
        entries = [("合同编号", "粘贴")] * 3  # 模拟 6 行输入框
        for i, (placeholder, btn_text) in enumerate(entries, start=0):
            frame = tk.Frame(parent)
            frame.grid(row=i, column=0, sticky="w", pady=8)

            # 创建 BooleanVar 并存储到实例变量中
            chk_var = tk.BooleanVar(value=True)

            # 复选框
            chk = tk.Checkbutton(frame, text="", variable=chk_var,
                                 command=lambda f=frame, c=chk_var: self.toggle_widgets(f, c))
            chk.config(font=("Arial", 18))  # 调整字体大小以增加高度
            chk.grid(row=0, column=2, sticky='w')

            # 输入框
            entry = PlaceholderEntry(self, frame, placeholder=placeholder, width=15)
            entry.config(font=("Arial", 16))  # 调整字体大小以增加高度
            entry.grid(row=0, column=1, sticky='w', padx=(5, 10))

            # 粘贴按钮
            btn_paste = tk.Button(frame, text=btn_text, command=lambda e=entry: self.handle_paste_click(e), font=("Arial", 12), height=1)
            btn_paste.grid(row=0, column=0, sticky='w', pady=(0, 0))

            # 将控件与复选框状态绑定
            chk_var.trace_add("write", lambda *args, f=frame, c=chk_var: self.toggle_widgets(f, c))
            self.frames_data[frame] = {
                "idx": i,
                "chk": chk_var,
                "chks":[chk],
                "entry": entry,
                "button": [btn_paste],
                "value": {}
            }
  


    def create_left_layout(self, parent):
        # 每一行包含：复选框、输入框、粘贴按钮
        entries = [("合同编号", "粘贴")] * 3  # 模拟 6 行输入框
        for i, (placeholder, btn_text) in enumerate(entries, start=0):
            frame = tk.Frame(parent)
            frame.grid(row=i, column=0, sticky="w", pady=8)

            # 创建 BooleanVar 并存储到实例变量中
            chk_var = tk.BooleanVar(value=True)

            # 复选框
            chk = tk.Checkbutton(frame, text="", variable=chk_var,
                                 command=lambda f=frame, c=chk_var: self.toggle_widgets(f, c))
            chk.config(font=("Arial", 18))  # 调整字体大小以增加高度
            chk.grid(row=0, column=0, sticky='w')

            # 输入框
            entry = PlaceholderEntry(self, frame, placeholder=placeholder, width=15)
            entry.config(font=("Arial", 16))  # 调整字体大小以增加高度
            entry.grid(row=0, column=1, sticky='w', padx=(0, 5))

            # 粘贴按钮
            btn_paste = tk.Button(frame, text=btn_text, command=lambda e=entry: self.handle_paste_click(e), font=("Arial", 12), height=1)
            btn_paste.grid(row=0, column=2, sticky='w', pady=(0, 0))

            # 将控件与复选框状态绑定
            chk_var.trace_add("write", lambda *args, f=frame, c=chk_var: self.toggle_widgets(f, c))
            self.frames_data[frame] = {
                "idx": i,
                "chk": chk_var,
                "chks":[chk],
                "entry": entry,
                "button": [btn_paste],
                "value": {}
            }


    def create_center_layout(self, parent):
        # 新增 Frame：下拉框和复选框
        top_frame = tk.Frame(parent, relief=tk.GROOVE, borderwidth=1)
        top_frame.grid(row=0, column=1, sticky="ns", pady=(0, 0))
        self.frames_data[top_frame] = {
            "idx": 0,
            "chk": self.chk_var_top,
            "entry": None,
            "button": [],
            "value": {}
        }
        # 右侧独立按钮
        buttons = ["菜单配置", "远程查找", "清空查找", "本地查找"]
        for i, btn_text in enumerate(buttons):
            btn = tk.Button(parent, text=btn_text, width=8, # height=1,
                            command=lambda t=btn_text: self.handle_button_click(t), font=("Arial", 12), height=1)
            btn.grid(row=i + 2, column=0, pady=7, sticky="ew")
            self.frames_data[top_frame]["button"].append(btn)


    def toggle_widgets(self, frame, chk_var):
        """根据复选框状态启用或禁用输入框和按钮，并调整文字颜色"""
        state = "normal" if chk_var.get() else "disabled"
        data = self.frames_data.get(frame, {})
        entry = data.get("entry")
        buttons = data.get("button", [])

        if entry:
            entry.config(state=state)
            # 根据复选框状态调整文字颜色
            if chk_var.get():
                entry.config(fg=entry.default_fg_color)  # 恢复默认颜色
            else:
                entry.config(fg="gray")  # 设置为灰色
        for button in buttons:
            button.config(state=state)


    def handle_paste_click(self, entry):
        """从剪贴板读取数据并填充到输入框"""
        try:
            clipboard_data = self.parent.clipboard_get().strip()
            if clipboard_data and isinstance(clipboard_data, str):  # 确保是字符串
                # 截取最长 25 个字符
                truncated_data = clipboard_data[:25]
                entry.delete(0, tk.END)
                entry.insert(0, truncated_data)
                entry.set_show()
                self.logger.debug(f"Pasted data into entry: {truncated_data}")
        except tk.TclError:
            self.logger.warning("Clipboard is empty or contains invalid data.")

    def handle_divide_click(self, entry):
        """处理计算按钮点击事件"""
        try:
            value = float(entry.get().split(' ')[0])
            result = value / 1.13
            rounded_result = round(result, 4)
            formatted_result = f"{rounded_result:.4f} new"
            entry.delete(0, tk.END)
            entry.insert(0, formatted_result)
            entry.set_show()
            self.logger.debug(f"计算结果: {formatted_result}")
        except Exception as e:
            self.logger.error("请输入有效的数字", alert=True)


    def handle_button_click(self, button_name):
        """处理右侧按钮点击事件"""
        self.logger.debug(f"Button clicked: {button_name}")
        if button_name == "清空查找":
            self.clear_all_frames()
        elif button_name == "本地查找":
            self.app.button_manager.handle_local_search()
        elif button_name == "远程查找":
            # messagebox.showinfo("提示", "远程查找功能暂未实现")
            self.app.button_manager.handle_remote_search()
            pass
        elif button_name == "菜单配置":
            self.app.button_manager.handle_show_menu()
        else:
            pass


    def handle_pull_click(self):
        self.app.button_manager.handle_pull_remote()

    def clear_all_frames(self):
        """清空左侧和计算 Frame 的内容并恢复初始状态"""
        def reset_frame(data, placeholder):
            """重置单个 Frame 的状态"""
            chk_var = data.get("chk")
            entry = data.get("entry")
            buttons = data.get("button", [])
            if entry:
                entry.delete(0, tk.END)
                entry.insert(0, placeholder)
                entry.config(fg=entry.placeholder_color, state="normal")
            for button in buttons:
                button.config(state="normal")
        # 清空左侧 Frame
        for frame, data in self.frames_data.items():
            if data.get("entry") and data["entry"].placeholder.startswith("合同编号"):
                reset_frame(data, "合同编号")
        # 清空计算 Frame
        for frame, data in self.frames_data.items():
            if data.get("entry") and data["entry"].placeholder.startswith("计算输入框"):
                reset_frame(data, "计算输入框/1.13") 
        self.logger.debug(f"清空输入框")


    def check_input_valid(self, value):
        if isinstance(value, list):
            self.logger.debug(f"value:{value}")
            for i in range(len(value)):
                for j in range(len(value)):
                    if i != j and value[i] in value[j]:
                        return False
        else:
            if not value or re.search(r'[\u4e00-\u9fff]', value):
                return False
        return True


    def get_search_info(self):
        try:
            last_chk = ''  # 用于去重，记录上一个处理的 order_number
            order = []     # 存储有效的 order_numbers
            calc_value = ''
            for frame, frame_data in self.frames_data.items():
                if frame_data.get("chk") and frame_data["chk"].get():  # 如果复选框被勾选
                    entry = frame_data.get("entry")
                    # 获取输入框内容并去除首尾空格
                    order_number = entry.get().strip().split(' ')[0]
                    # 如果 order_number 为空或与上一个相同，跳过
                    if not order_number or last_chk == order_number:
                        continue
                    # 验证 order_number 是否有效
                    if not self.check_input_valid(order_number):
                        continue
                    # 记录当前 order_number
                    order.append(order_number)
            if len(order):
                if self.check_input_valid(order) is False:
                    order, calc_value = False, ''
        except Exception as e:
            # 记录错误日志
            self.logger.error(f"获取查找信息失败：{e}", alert=True)
            order, calc_value = [], ''
        finally:
            return order, calc_value

    def toggle_buttons_state(self, state):
        """
        一次性禁用或启用所有按钮
        :param state: "disabled" 或 "normal"
        """
        try:
            # 遍历 frames_data
            for frame_data in self.frames_data.values():
                # 获取按钮列表
                buttons = frame_data.get("button", [])
                for button in buttons:
                    if isinstance(button, tk.Button):  # 确保是按钮控件
                        button.config(state=state)  # 设置按钮状态
                entry = frame_data.get("entry")
                # for entry in entrys:
                if isinstance(entry, tk.Entry):  # 确保是输入框控件
                    entry.config(state=state)  # 设置输入框状态
                chks = frame_data.get("chks",[])
                for chk in chks:
                    if isinstance(chk, tk.Checkbutton):  # 确保是复选框控件
                        chk.config(state=state)  # 设置复选框状态
        except Exception as e:
            self.logger.error(f"设置按钮状态失败：{e}", alert=True)


if __name__ == "__main__":
    import tkinter as tk
    from tkinter import messagebox

    class MockLogger:
        """模拟日志记录器"""
        def __init__(self):
            self.level = ''
        def update_level(self,level):
            print('update_level')
            pass
        def info(self, message, alert=False):
            print(f"[INFO] {message}")
            if alert:
                messagebox.showinfo("Info", message)

        def debug(self, message):
            print(f"[DEBUG] {message}")

        def error(self, message, alert=False):
            print(f"[ERROR] {message}")
            if alert:
                messagebox.showerror("Error", message)

    class MockApp:
        """模拟主应用程序"""
        def __init__(self):
            self.logger = MockLogger()
            self.data_manager = MockDataManager()

    class MockDataManager:
        """模拟数据管理器"""
        def __init__(self):
            self.remote_path = ''
        def insert_data_to_table(self, data):
            print(f"[DATA INSERTED] {data}")


    # 创建主窗口
    root = tk.Tk()
    root.title("FrameManager 测试")
    app = MockApp()
    frame_manager = FrameManager(root, app)

    # 模拟剪贴板内容
    root.clipboard_clear()
    root.clipboard_append("abc123")

    # 自动填充第一个框架的输入框并测试功能
    def test_frame_functionality():
        try:
            # 获取第一个框架
            frame = list(frame_manager.frames_data.keys())[0]
            frame_data = frame_manager.frames_data[frame]

            # 模拟勾选复选框
            chk_var = frame_data["chk_var"]
            chk_var.set(True)
            frame_manager.toggle_widgets(frame)

            # 模拟粘贴操作
            entries = [w for w in frame_data["input_widgets"] if isinstance(w, (tk.Entry, PlaceholderEntry))]
            for entry in entries:
                frame_manager.handle_paste_click(entry)
            # 模拟记录操作
            frame_manager.handle_record_click(frame)

            # 测试清空输入框功能
            frame_manager.handle_clear_inputs()

        except Exception as e:
            print(f"测试失败: {e}")
    # 启动主循环
    root.mainloop()
