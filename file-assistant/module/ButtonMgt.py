import re
import tkinter as tk
import threading
import os
import time
from tkinter import ttk
from tkinter import messagebox

from module.EditEntryMgt import PlaceholderEntry

class ButtonManager:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.logger = self.app.logger
        self.thread_running = False
        self.chk_var_top_val = True
        # 初始化表格窗口（初始为None）
        self.table_window = None
        self.table_table_ret = None
        self.table_path_ret = None
        self.chk_var_top = tk.BooleanVar(value=self.chk_var_top_val)
        self.thread_event = threading.Event()  # 用于线程间通信
        self.selected_option = tk.StringVar(value="INFO")  # 下拉框的默认值
        self.handle_dropdown_change()
        self.entry_pull = None

    def handle_show_menu(self):
        """显示配置页面"""
        config_window = tk.Toplevel(self.parent)
        config_window.title("配置")
        self.center_sub_window(config_window, self.parent)
        config_window.transient(self.parent)  # 设置为子窗口
        config_window.geometry("370x110")
        config_window.resizable(False, False)

        # 禁用主页面，直到配置页面关闭
        config_window.grab_set()  # 模态窗口
        config_window.protocol("WM_DELETE_WINDOW", lambda: self.close_config_window(config_window))  # 关闭时释放主页面

        # 创建顶部控件（删除按钮、下拉框、复选框）
        top_frame = self.create_top_frame(config_window)
        top_frame.pack(padx=10, pady=(10, 5), fill="x")

        # 创建底部控件（输入框和拉取按钮）
        input_frame, btn_pull = self.create_input_frame(config_window)
        input_frame.pack(padx=10, pady=(5, 10), fill="x")

        # 绑定拉取按钮事件
        btn_pull.config(command=lambda: self.handle_pull_remote(config_window, [top_frame, input_frame]))


    def close_config_window(self, config_window):
        """关闭配置页面并释放主页面"""
        config_window.grab_release()  # 释放模态
        config_window.destroy()


    def create_top_frame(self, parent):
        """创建顶部控件框架"""
        frame = tk.Frame(parent)

        # 删除数据库按钮
        tk.Button(
            frame, text="删除数据库", width=10,
            command=lambda: self.confirm_do_process(self.app.data_manager.delete_table_db_file),
            # font=("Arial", 12), height=1
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        # 删除路径库按钮
        tk.Button(
            frame, text="删除路径库", width=10,
            command=lambda: self.confirm_do_process(self.app.data_manager.delete_path_db_file),
            # font=("Arial", 12), height=1
        ).grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # 下拉框
        options = ["INFO", "DEBUG"]
        dropdown = ttk.Combobox(frame, textvariable=self.selected_option, values=options, state="readonly", width=7)
        dropdown.grid(row=0, column=2, padx=5, pady=5, sticky="w")
        dropdown.bind("<<ComboboxSelected>>", lambda event: self.handle_dropdown_change())
        self.handle_dropdown_change()

        # 复选框
        tk.Checkbutton(
            frame, text="打开文件", variable=self.chk_var_top,
            command=lambda: self.handle_default_open_toggle(self.chk_var_top)
        ).grid(row=0, column=3, padx=5, pady=5, sticky="e")

        return frame


    def create_input_frame(self, parent):
        """创建底部控件框架"""
        frame = tk.Frame(parent)

        # 输入框
        self.entry_pull = PlaceholderEntry(self, frame, placeholder="", width=35)
        self.entry_pull.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_pull.insert(0, self.app.data_manager.remote_path)

        # 拉取按钮
        btn_pull = tk.Button(
            frame, text="拉取", width=10,
            # font=("Arial", 12), height=1
        )
        btn_pull.grid(row=0, column=1, padx=5, pady=5, sticky="e")

        return frame, btn_pull


    def toggle_widgets_state(self, widgets, state):
        """
        统一启用或禁用一组控件
        :param widgets: 控件列表或框架
        :param state: "enable" 或 "disable"，决定启用或禁用
        """
        if widgets is None:
            return
        for widget in widgets:
            if isinstance(widget, tk.Widget):  # 检查是否是 Tkinter 控件
                if isinstance(widget, tk.Frame):  # 如果是 Frame，则递归处理其子控件
                    self.toggle_widgets_state(widget.winfo_children(), state)
                elif isinstance(widget, ttk.Combobox):  # ttk.Combobox 需要特殊处理
                    widget.config(state="readonly" if state == "enable" else "disabled")
                else:  # 其他控件尝试设置 state 属性
                    try:
                        widget.config(state="normal" if state == "enable" else "disabled")
                    except Exception:
                        pass  # 忽略不支持 state 属性的控件
            else:
                self.logger.info(f"Unsupported widget type: {type(widget)}")


    def confirm_do_process(self, func):
        result = messagebox.askyesno("确认", f"确定需要执行操作")
        if result:
            self.logger.debug(f"confirm_do_process:{func}")
            func()
            messagebox.showinfo("Info", "已完成")

    def handle_dropdown_change(self):
        """处理下拉框选择变化事件"""
        new_level = self.selected_option.get()
        self.logger.info(f"Dropdown changed to: {new_level}")
        self.app.logger.update_level(new_level)

    def handle_default_open_toggle(self, chk_var):
        """处理‘默认打开文件’复选框的切换事件"""
        is_checked = chk_var.get()
        self.chk_var_top_val = is_checked
        self.logger.debug(f"‘默认打开文件’复选框状态切换为: {'勾选' if is_checked else '未勾选'}")

    def center_sub_window(self, window, parent):
        """将窗口居中显示于父窗口"""
        # window.update_idletasks()  # 更新窗口信息
        width = window.winfo_width()  # 获取弹窗宽度
        height = window.winfo_height()  # 获取弹窗高度
        # 获取父窗口的位置和尺寸
        main_x = parent.winfo_x()  # 父窗口的 x 坐标
        main_y = parent.winfo_y()  # 父窗口的 y 坐标
        main_width = parent.winfo_width()   # 父窗口的宽度
        main_height = parent.winfo_height()  # 父窗口的高度
        # 计算弹窗的位置
        x = main_x + (main_width - width) // 2  # 弹窗的 x 坐标
        y = main_y + (main_height - height) // 2  # 弹窗的 y 坐标
        # 设置弹窗的位置
        window.geometry(f"350x140+{x}+{y}")


    def open_files_with_system_tools(self, ret_list):
        """
        使用系统工具打开文件。
        如果输入是列表，则按原逻辑处理。
        如果输入是字典，则提取 table_ret 和 path_ret 中的路径并打开文件。
        """
        self.logger.debug(f"ret_list: {ret_list}")

        # 提取路径的辅助函数
        def extract_paths(data):
            """从字典或列表中提取有效路径"""
            paths = []
            if isinstance(data, dict):
                # 提取 table_ret 和 path_ret 中的路径
                table_ret = data.get("table_ret", [])
                path_ret = data.get("path_ret", [])
                for item in table_ret + path_ret:
                    path = item.get("path")
                    if path:  # 确保路径不为空
                        paths.append(path)
            elif isinstance(data, list):
                # 直接使用列表中的路径
                paths = [path for path in data if path]
            return paths

        # 打开文件的辅助函数
        def open_files(paths):
            """打开文件列表中的文件"""
            for idx, file_path in enumerate(paths):
                try:
                    if os.name == 'nt':  # Windows 系统
                        os.startfile(file_path)
                        self.logger.info(f"成功打开文件: {file_path}")
                        if idx > 8:  # 限制最多打开9个文件
                            self.logger.warning(f"文件数量超过8个，只打开一部分", alert=True)
                            return
                    else:
                        self.logger.warning(f"error: 无法在 {os.name} 系统上打开文件", alert=True)
                except Exception as e:
                    self.logger.warning(f"无法打开文件 {file_path}: {e}", alert=True)

        # 主逻辑：根据输入类型提取路径并打开文件
        if isinstance(ret_list, (dict, list)):
            paths_to_open = extract_paths(ret_list)
            if paths_to_open:
                open_files(paths_to_open)
            else:
                self.logger.warning("未找到有效的文件路径", alert=True)
        else:
            self.logger.error("输入类型错误，仅支持字典或列表类型", alert=True)


    def handle_local_search(self, event=None):
        """本地查找按钮槽函数：从所有已勾选的frame中获取订单号"""
        if self.thread_running is True:
            self.logger.warning("其他任务在运行", alert=True)
            return
        order_list, calc_value = self.app.frame_manager.get_search_info()
        if order_list is False:
            self.reset_table()
            self.logger.warning("出现重复订单号", alert=True)
            return
        elif len(order_list) == 0:
            self.reset_table()
            self.logger.warning("无有效订单号", alert=True)
            return
        self.logger.debug(f"order_list:{order_list}")
        self.thread_running = True
        threading.Thread(target=self.run_search_thread, args=(order_list, True, ), daemon=True).start()
        self.app.frame_manager.toggle_buttons_state("disable")

    def run_search_thread(self, order_list:list, local_search=True):
        try:
            less_orders = []       
            table_ret, path_ret = [],[]     
            if local_search:
                table_ret, table_match_order = self.app.data_manager.list_orders(order_list)
                if table_ret is False:
                    self.thread_running = False
                    self.app.frame_manager.toggle_buttons_state("normal")
                    return
                less_orders = list(set(order_list) - set(table_match_order))
                self.logger.debug(f"table_ret: {table_ret}")
                self.logger.debug(f"table_match_order: {table_match_order}")
                self.logger.debug(f"less_orders:{less_orders}")
                if len(table_match_order) != len(order_list): # 还需要去 path db 中查找
                    path_ret, path_match_order = self.app.data_manager.search_file_from_db(less_orders)
                    if path_ret is False:
                        self.thread_running = False
                        self.app.frame_manager.toggle_buttons_state("normal")
                        return
                    less_orders = list(set(less_orders) - set(path_match_order))
            else:
                path_ret, path_match_order = self.app.data_manager.search_file_from_db(order_list)
                if path_ret is False:
                    self.thread_running = False
                    self.app.frame_manager.toggle_buttons_state("normal")
                    return
                less_orders = list(set(order_list) - set(path_match_order))
            
            if len(path_ret) or len(less_orders):
                self.logger.debug(f"path_ret: {path_ret}")
                self.logger.debug(f"path_match_order: {path_match_order}")
                self.logger.debug(f"less_orders:{less_orders}")

            if len(less_orders) == len(order_list): # 全部 order 都没找到
                self.reset_table()
                self.logger.warning(f"全部订单号未找到 \n {less_orders}", alert=True)
            else:
                if len(less_orders) != 0: # 部分 order 在table 和 path 中都没找到
                    messagebox.showinfo('提示',f"部分订单号未找到 \n {less_orders}")
                    # self.logger.info(f"部分订单号未找到 \n {less_orders}", alert=True)
                else:
                    self.logger.debug(f"全部订单号都匹配到 {table_ret} {path_ret}")
                
                ret = {"table_ret":table_ret, "path_ret":path_ret, "less_orders":less_orders}
                try:
                    if self.chk_var_top.get():
                        self.open_files_with_system_tools(ret)
                except Exception as e:
                    self.logger.debug(f"默认不打开文件: {e}")
                self.parent.after(0, lambda: self.open_result_window(ret))
                # SearchResultWindow(self.parent, self.app, ret)

        except Exception as e:
            self.logger.error(f"发生错误: {e}")
        finally:
            self.thread_running = False
            self.app.frame_manager.toggle_buttons_state("normal")
    

    def open_result_window(self, ret):
        # for item in self.app.frame_manager.ret.table_table_ret.get_children():
        #     self.app.frame_manager.ret.table_table_ret.delete(item)
        self.clear_table_table_ret()
        self.app.frame_manager.ret.insert_data_into_table(self.app.frame_manager.ret.table_table_ret,ret['table_ret'])
        # for item in self.app.frame_manager.ret.table_path_ret.get_children():
        #     self.app.frame_manager.ret.table_path_ret.delete(item)
        self.clear_table_path_ret()
        self.app.frame_manager.ret.insert_data_into_table(self.app.frame_manager.ret.table_path_ret,ret['path_ret'])


    def clear_table_table_ret(self):
        """清空搜索结果的表格"""
        for item in self.app.frame_manager.ret.table_table_ret.get_children():
            self.app.frame_manager.ret.table_table_ret.delete(item)
        


    def clear_table_path_ret(self):
        """清空路径的表格"""
        for item in self.app.frame_manager.ret.table_path_ret.get_children():
            self.app.frame_manager.ret.table_path_ret.delete(item)
    

    def reset_table(self):
        """未匹配到结果就重置搜索结果的表格与路径的表格"""
        self.clear_table_table_ret()
        self.clear_table_path_ret()
        self.app.frame_manager.ret.table_table_ret.configure(height=1)
        self.app.frame_manager.ret.table_path_ret.configure(height=1)
        


    def handle_remote_search(self, event=None):
        if self.thread_running is True:
            self.logger.warning("其他任务在运行", alert=True)
            return
        order_list, material = self.app.frame_manager.get_search_info()
        if order_list is False:
            self.reset_table()
            self.logger.warning("出现重复订单号", alert=True)
            return
        elif len(order_list) == 0:
            self.reset_table()
            self.logger.warning("无有效订单号", alert=True)
            return
        self.handle_pull_remote()
        if self.thread_running:
            self.check_thread_completion(order_list)

    def handle_pull_remote(self, config_window=None, frames_to_disable=None):
        if self.thread_running is True:
            self.logger.warning("其他任务在运行", alert=True)
            return
        if frames_to_disable is not None:
            user_path = self.entry_pull.get().strip()
        else:
            user_path = self.app.data_manager.remote_path
        if not user_path:
            self.logger.error("请输入文件路径！", alert=True)
            return
        user_path = self.app.data_manager.normalize_path(user_path)
        if not os.path.exists(user_path):
            self.logger.error(f"路径不存在: {user_path}", alert=True)
            return
        if not os.path.isdir(user_path):
            self.logger.error(f"路径不是目录: {user_path}", alert=True)
            return
        self.thread_running = True
        threading.Thread(target=self.run_pull_thread, args=(user_path, config_window, frames_to_disable), daemon=True).start()
        self.app.frame_manager.toggle_buttons_state("disable")
        self.toggle_widgets_state(frames_to_disable, "disable")

    def run_pull_thread(self, user_path, config_window=None, frames_to_disable=None):
        """在后台线程中执行拉取逻辑"""
        try:
            # 规范化路径
            self.logger.info(f"拉取路径: {user_path}")
            self.logger.info(f"拉取中 ... ^-^", alert=True)
            start_time = time.time()

            # 保存路径到 path db 文件
            self.app.data_manager.save_remote_paths_to_db(user_path)
            self.app.data_manager.save_cfg_to_file('remote_path', user_path)
            self.logger.info(f"路径已保存到 {self.app.data_manager.path_file}  ^v^")
            elapsed_time = round(time.time() - start_time, 2)
            self.logger.info(f"拉取完成，耗时 {elapsed_time} 秒")
            if frames_to_disable is not None:
                messagebox.showinfo("Info", f"拉取完成，耗时 {elapsed_time} 秒")
        except Exception as e:
            self.logger.error(f"发生错误: {e}", alert=True)
        finally:
            self.thread_running = False
            self.app.frame_manager.toggle_buttons_state("normal")
            self.thread_event.set()
            # 恢复所有控件
            if frames_to_disable is not None:
                self.toggle_widgets_state(frames_to_disable, "enable")

    def check_thread_completion(self, order_list):
        """每 0.5 秒检查一次线程是否完成"""
        if not self.thread_event.is_set() and self.thread_running:  # 如果事件未被设置
            threading.Timer(0.5, self.check_thread_completion, args=(order_list,)).start()  # 0.5 秒后再次检查
        else:
            self.logger.info("已拉取远程目录信息")
            self.thread_running = True
            threading.Thread(target=self.run_search_thread, args=(order_list, False, ), daemon=True).start()
            self.app.frame_manager.toggle_buttons_state("disable")



# 测试主函数
if __name__ == "__main__":
    pass
