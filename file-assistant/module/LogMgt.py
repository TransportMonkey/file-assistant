import logging
import threading
import tkinter as tk
from tkinter import messagebox
import tkinter as tk
from tkinter import ttk


class NotificationManager:
    def __init__(self, root):
        self.root = root

    def show_toast(self, message, duration=3000, max_line_length=20, font_size=12):
        """
        显示一个轻量级的 Toast 弹窗。

        :param message: 提示信息
        :param duration: 弹窗显示时间（毫秒，默认 3000 毫秒）
        :param max_line_length: 每行最大字数（默认 16 个字）
        """
        # 使用 root.after() 将 Tkinter 操作放到主线程中执行
        self.root.after(0, self._show_toast_internal, message, duration, max_line_length, font_size)

    def _show_toast_internal(self, message, duration, max_line_length, font_size):
        # 创建 Toplevel 窗口
        toast = tk.Toplevel(self.root)
        toast.overrideredirect(True)  # 去掉窗口边框
        toast.attributes("-alpha", 0.9)  # 设置透明度
        # toast.attributes("-topmost", True)  # 置顶显示

        # 处理文字换行
        wrapped_message = message # self._wrap_text(message, max_line_length)
        # 添加提示内容
        label = ttk.Label(
            toast,
            text=wrapped_message,
            background="#333333",
            foreground="#ffffff",
            padding=(5, 1),  # 调整内边距（左右10，上下5）
            font=("微软雅黑", font_size),  # 设置字体和大小
            wraplength=max_line_length * (font_size + 2),  # 根据字体大小调整换行宽度
            justify="left",  # 左对齐
        )
        label.pack()
        # 更新窗口大小以适应内容
        toast.update_idletasks()  # 强制更新布局
        self._adjust_size(toast)  # 调整弹窗大小
        self._set_position(toast)  # 设置弹窗位置

        # 设置自动关闭
        toast.after(duration, toast.destroy)

    def _wrap_text(self, text, max_line_length):
        """
        将文字按指定长度换行。

        :param text: 原始文字
        :param max_line_length: 每行最大字数
        :return: 换行后的文字
        """
        if not text:  # 处理空字符串的情况
            return ""

        lines = []
        current_line = ""

        for word in text.split():
            # 如果当前行加上新单词不超过最大长度，则添加到当前行
            if len(current_line) + len(word) + (1 if current_line else 0) <= max_line_length:
                current_line += (" " + word if current_line else word)
            else:
                # 否则将当前行添加到结果中，并开始新的一行
                lines.append(current_line)
                current_line = word

        # 添加最后一行
        if current_line:
            lines.append(current_line)

        return "\n".join(lines)

    def _adjust_size(self, window):
        """
        根据文字内容调整弹窗大小。

        :param window: 弹窗窗口
        """
        # 获取文字的宽度和高度
        text_width = window.winfo_reqwidth()
        text_height = window.winfo_reqheight()

        # 设置弹窗大小（留一些边距）
        toast_width = text_width + 20  # 左右边距
        toast_height = text_height + 10  # 上下边距
        window.geometry(f"{toast_width}x{toast_height}")

    def _set_position(self, window):
        """
        将弹窗定位在主界面的右下角。

        :param window: 弹窗窗口
        """
        # 获取主窗口的位置和大小
        root_x = self.root.winfo_x() + 90
        root_y = self.root.winfo_y() + 20
        root_width = self.root.winfo_width()
        root_height = self.root.winfo_height()

        # 获取弹窗的大小
        toast_width = window.winfo_width()
        toast_height = window.winfo_height()

        # 计算弹窗的位置（主窗口右下角）
        x = root_x+120 # root_width - toast_width - 20  # 20 是边距
        y = root_y + root_height - toast_height + 30  # 20 是边距

        # 设置弹窗位置
        window.geometry(f"+{x}+{y}")


class Logger:
    def __init__(self, parent, log_file='app.log', log_level=logging.DEBUG):
        """
        初始化日志类
        :param log_file: 日志文件路径，默认为 './log/app.log'
        :param log_level: 日志级别，默认为 logging.DEBUG
        """
        self.log_file = log_file
        self.log_level = log_level
        self.parent = parent
        # 初始化 NotificationManager
        self.notice = NotificationManager(self.parent)

        # 检查日志文件是否存在，如果存在则清空
        with open(self.log_file, 'w+'):
            pass  # 清空文件内容

        # 配置日志记录
        logging.basicConfig(
            level=self.log_level,  # 设置日志级别
            format='%(asctime)s | %(levelname)s | %(message)s',  # 设置日志格式
            handlers=[
                logging.FileHandler(self.log_file),  # 输出到文件
                logging.StreamHandler()  # 输出到控制台
            ]
        )

    def update_level(self, level):
        level = logging.DEBUG if level == "DEBUG" else logging.INFO
        logging.getLogger().setLevel(level)

    def debug(self, message):
        """记录调试信息"""
        logging.debug(message)

    def info(self, message, alert=None):
        """记录普通信息"""
        logging.info(message)
        if alert is True:
            self.notice.show_toast(message)
        elif alert is not None:
            self.notice.show_toast(alert)

    def warning(self, message, alert=None):
        """记录警告信息"""
        logging.warning(message)
        if alert is True:
            messagebox.showwarning('警告', message)
        elif alert is not None:
            messagebox.showwarning('警告', alert)

    def error(self, message, alert=None):
        """记录错误信息"""
        logging.error(message)
        if alert is True:
            messagebox.showerror('错误', message)
        elif alert is not None:
            messagebox.showerror('错误', alert)

    def critical(self, message, alert=None):
        """记录严重错误信息"""
        logging.critical(message)
        if alert is True:
            messagebox.showerror('严重错误', message)
        if alert is not None:
            messagebox.showerror('严重错误', alert)


# 示例用法
if __name__ == "__main__":
    # 创建主窗口
    root = tk.Tk()
    root.geometry("400x300")
    root.title("主窗口")

    logger = Logger(root)

    # 添加按钮用于触发 Toast 弹窗
    def show_toast():
        logger.debug('这是一个调试信息')
        logger.info('这是一个普通信息', alert=True)
        logger.warning('这是一个警告信息', alert=True)
        logger.error('这是一个错误信息')
        logger.critical('这是一个严重错误信息')
        # notification_manager.show_toast("这是一个轻量级提示，文字长度超过16个字时会自动换行，非常灵活！     13123 2eadasda sdd132 2 12 1 12", 3000)


    def start_thread():
        thread = threading.Thread(target=show_toast)
        thread.start()

    toast_button = tk.Button(root, text="显示 Toast 弹窗", command=start_thread)
    toast_button.pack(pady=10)

    # 运行主循环
    root.mainloop()

    # # 创建日志对象
    # logger = Logger(root, root)
    # 记录不同级别的日志
    # logger.debug('这是一个调试信息')
    # logger.info('这是一个普通信息', alert=True)
    # logger.warning('这是一个警告信息', alert=True)
    # logger.error('这是一个错误信息')
    # logger.critical('这是一个严重错误信息')