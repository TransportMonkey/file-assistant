from functools import partial
import re
from tkinter import ttk
import os,time
import tkinter as tk

import tkinter as tk
from tkinter import ttk

SCALE_FACTOR = 1.25


class SearchResult:
    def __init__(self, parent, app, table_bottom_frame):
        # 定义表格列名
        self.scale_factor = SCALE_FACTOR  # 缩放比例
        self.columns = ("路径", "订单号", "物料号", "价格")
        self.parent = parent
        self.app = app
        self.logger = self.app.logger
        self.table_bottom_frame = table_bottom_frame
        self.order_set = []
        self.table_table_ret = None
        self.table_path_ret = None
    

    def on_double_click(self, event, table):
        """只能修改物料号、价格"""
        try:
            item = table.selection()[0]
            col = table.identify_column(event.x)
            col_num = int(col[1:]) - 1
            # 文件路径、订单号则不进行编辑
            if col_num == 0 or col_num == 1:
                return
            values = table.item(item, 'values')
            if col_num >= len(values):
                return
            value = values[col_num]
            edit_item = item
            edit_col = col_num

            x, y, width, height = table.bbox(item, col)
            entry = ttk.Entry(table)
            entry.place(x=x, y=y, width=width, height=height)
            entry.insert(0, value)
            entry.focus()

            # 绑定事件（确保参数正确传递）
            entry.bind("<Return>", 
                    lambda e, e_=entry, item=edit_item, col=edit_col, t=table: 
                    self.save_changes(e, e_, item, col, t))
            entry.bind("<Escape>", 
                    lambda e, e_=entry: self.cancel_edit(e, e_))
            entry.bind("<FocusOut>",
                  lambda e, e_=entry, item=edit_item, col=edit_col, t=table: 
                  self.save_changes(e, e_, item, col, t))


            # entry.bind("<Return>", lambda event, entry=entry, item=edit_item, col=edit_col, t=table:self.save_changes(event, entry, item, col, t))
            # # 绑定取消输入的操作
            # entry.bind("<Escape>", lambda event,entry=entry:self.cancel_edit(event, entry))
            # # 绑定保存修改的数据
            # entry.bind("<FocusOut>", lambda event, entry=entry, item=edit_item, col=edit_col, t=table:self.save_changes(event, entry, item, col, t))
        except Exception as e:
            # table_table_ret/table_path_ret有数据加载成功才能做双击操作
            pass
    

    def save_changes(self, event, entry, edit_item, edit_col, table):
        """保存当前修改的数据"""
        if not entry.winfo_exists():  # 检查entry是否还存在
            return
        # 解除所有绑定事件
        entry.unbind("<Return>")
        entry.unbind("<Escape>")
        entry.unbind("<FocusOut>")
        # 处理价格是否为有效值
        if edit_col == 3:
            cal_ret = self.handle_divide_click(entry)
            if cal_ret == 'cal_error':
               entry.delete(0, tk.END)
            #    # 直接解绑事件
            #    entry.unbind("<Return>")
            #    entry.unbind("<FocusOut>")
               entry.destroy()
               return
        new_value = entry.get()
        values = list(table.item(edit_item, 'values'))
        values[edit_col] = new_value
        table.item(edit_item, values=values)
        entry.destroy()
        selected_item = table.selection()
        if selected_item:
            tags = table.item(selected_item, "tags")
        ModifyData(self.parent,self.app, values,tags[1], lambda updated_values, t=table: self.update_table_row(updated_values, t))
    

    def cancel_edit(self, event, entry):
        """取消输入操作"""
        # entry.destroy()
        if entry.winfo_exists():
            entry.destroy()

    
    def create_table_table_ret(self, height=1):
        """创建搜索结果的表格"""
        # 创建 Frame 容器
        frame_table_ret = tk.Frame(self.table_bottom_frame)
        frame_table_ret.pack(fill="both", expand=True, padx=10, pady=2)  # 减少间距
        # 创建 table_ret 表格
        self.table_table_ret = ttk.Treeview(frame_table_ret, columns=self.columns, show="headings", height=height)
        self.setup_table(self.table_table_ret)
        self.add_right_click_menu(self.table_table_ret)


    def init_table_table_ret(self, matched_data):
        """初始化搜索结果的表格"""
        self.create_table_table_ret(len(matched_data["table_ret"]))
        # self.setup_table(self.table_table_ret)
        table_table_ret = self.table_table_ret
        return table_table_ret


    def create_table_path_ret(self, height1=1, height2=1):
        """创建路径表格"""
        # 创建 Frame 容器
        frame_path_ret = tk.Frame(self.table_bottom_frame)
        frame_path_ret.pack(fill="both", expand=True, padx=10, pady=2)  # 减少间距
        # 创建 path_ret 表格
        self.table_path_ret = ttk.Treeview(frame_path_ret, columns=self.columns, show="headings", height=(height1 + height2)-1)
        self.setup_table(self.table_path_ret)
        self.add_right_click_menu(self.table_path_ret,self.table_table_ret)
    
    
    def init_table_path_ret(self, matched_data):
        """初始化路径表格"""
        self.create_table_path_ret(len(matched_data["path_ret"]),len(matched_data["less_orders"]))
        # self.setup_table(self.table_path_ret)
        if matched_data["less_orders"]:
            self.append_less_orders_to_table(self.table_path_ret, matched_data["less_orders"])
        table_path_ret = self.table_path_ret
        return table_path_ret
    

    def setup_table(self, table):
        """设置表格的列名、列宽和滚动条"""
        style = ttk.Style()
        style.configure("Treeview", font=("Arial", int(10 * self.scale_factor)))
        for col in self.columns:
            table.heading(col, text=col)
            table.column(col, width=int(120 * self.scale_factor), anchor="w")  # 列宽放大

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table.master, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # 将表格放置在 Frame 中
        table.pack(fill="both", expand=True)

        # 绑定路径单击事件
        table.tag_bind("clickable", "<Button-1>", lambda event, t=table: self.on_path_click(event, t))
        # 绑定表格双击事件
        table.bind("<Double-1>", lambda event, t=table: self.on_double_click(event, t))


    def add_right_click_menu(self, table, expanse_table=None):
        """为表格添加右键菜单"""
        right_click_menu = tk.Menu(self.table_bottom_frame, tearoff=0)
        right_click_menu.add_command(label="记录", 
                                     font=("Arial", int(12 * self.scale_factor)),
                                     command=lambda t=table, t1=expanse_table: self.on_record(t, t1))
        
        # 仅在 table_ret 表格中添加“删除”选项
        if table is self.table_table_ret:
            right_click_menu.add_command(label="删除",
                                         font=("Arial", int(12 * self.scale_factor)),
                                          command=lambda t=table: self.on_delete(t))
        
        # 仅在 table_path_ret 表格中添加“取消”选项
        if table is self.table_path_ret:
            right_click_menu.add_command(label="取消",
                                         font=("Arial", int(12 * self.scale_factor)),
                                          command=lambda t=table: self.unselect_row(t))
        
        table.bind("<Button-3>", lambda event, t=table, m=right_click_menu: self.show_right_click_menu(event, t, m))


    def unselect_row(self, table):
        """取消选中的行"""
        selected_items = table.selection()
        if selected_items:
            # 取消选中行
            table.selection_remove(selected_items)


    def insert_data_into_table(self, table, data):
        """向表格中插入数据"""
        items = table.get_children()
        for item in items:
            self.order_set.append(table.item(item)['values'][1])
        if len(items) != 0:
            for row in data:
                order_number = row.get("order_number", "")
                material = row.get("material", "") or ""
                price = row.get("price", "") or ""
                path = row.get("path", "")
                file_name = os.path.basename(path) if path else ""
                if order_number not in list(set(self.order_set)):
                    item_id = table.insert("", "end", values=(file_name, order_number, material, price))
                    if path:
                        table.item(item_id, tags=("clickable", path))
            self.adjust_table_height(table)
        else:
            for row in data:
                order_number = row.get("order_number", "")
                material = row.get("material", "") or ""
                price = row.get("price", "") or ""
                path = row.get("path", "")
                file_name = os.path.basename(path) if path else ""
                item_id = table.insert("", "end", values=(file_name, order_number, material, price))
                if path:
                    table.item(item_id, tags=("clickable", path))
            self.adjust_table_height(table)


    def append_less_orders_to_table(self, table, less_orders):
        """将 less_orders 数据追加到表格中"""
        for order_number in less_orders:
            item_id = table.insert("", "end", values=("", order_number, "", ""))
            table.item(item_id, tags=("non-clickable",))  # 标记为不可点击


    def on_path_click(self, event, table):
        """处理路径点击事件"""
        region = table.identify_region(event.x, event.y)
        if region == "cell":  # 确保点击的是单元格
            item = table.identify_row(event.y)  # 获取行 ID
            column = table.identify_column(event.x)  # 获取列 ID
            if item and column == "#1":  # 确保点击的是路径列（第1列）
                tags = table.item(item, "tags")  # 获取该行的标签
                if "clickable" in tags:  # 确保是可点击的路径
                    path = tags[1]  # 提取路径（标签中的第二个值）
                    self.confirm_open_file(path)


    def confirm_open_file(self, path):
        """弹出确认窗口，询问是否打开文件"""
        confirm_window = tk.Toplevel(self.table_bottom_frame)
        confirm_window.title("确认")
        self.center_sub_window(confirm_window, self.parent)
        confirm_window.transient(self.table_bottom_frame)
        confirm_window.grab_set()
        path = path[path.rfind('\\')+1:]
        message_label = tk.Label(confirm_window, text=f"是否打开文件：\n{path}")
        message_label.pack(padx=10, pady=10)

        def on_confirm():
            confirm_window.destroy()
            self.handle_path_click(path)

        def on_cancel():
            confirm_window.destroy()

        confirm_button = tk.Button(confirm_window, text="确定", command=on_confirm)
        cancel_button = tk.Button(confirm_window, text="取消", command=on_cancel)
        confirm_button.pack(side="left", padx=10, pady=5)
        cancel_button.pack(side="right", padx=10, pady=5)
    

    def handle_divide_click(self, entry):
        """处理计算按钮点击事件"""
        err_info = ''
        try:
            if re.match(r'^\d+$|^\d*\.\d+$',str(entry.get())):
                value = float(entry.get())
                result = value / self.app.data_manager.tex
                rounded_result = round(result, 4)
                formatted_result = f"{rounded_result:.4f}"
                entry.delete(0, tk.END)
                entry.insert(0, formatted_result)
                self.logger.debug(f"计算结果: {formatted_result}")
            else:
                raise ValueError
        except Exception as e:
            self.logger.error("请输入有效的数字", alert=True)
            err_info = 'cal_error'
        finally:
            return err_info
    
   
    def handle_table_item(self, table, selected_item):
        """处理表格item方法"""
        col_1_val = table.set(selected_item,self.columns[0])
        col_2_val = table.set(selected_item,self.columns[1])
        col_3_val = table.set(selected_item,self.columns[2])
        col_4_val = table.set(selected_item,self.columns[3])
        order_info = [col_1_val,col_2_val,col_3_val,col_4_val]
        return order_info


    def handle_path_click(self, path):
        """槽函数：处理路径点击跳转"""
        self.logger.debug(f"路径被点击: {path}")
        # 在这里实现跳转逻辑，例如调用其他函数或打开文件
        if hasattr(self.app, "button_manager"):
            self.app.button_manager.open_files_with_system_tools([path,])


    def show_right_click_menu(self, event, table, menu):
        """显示右键菜单"""
        item = table.identify_row(event.y)
        if item:
            table.selection_set(item)  # 选中当前行
            menu.post(event.x_root, event.y_root)


    def update_table_row(self, updated_values, table):
        """更新表格中的某一行"""
        selected_item = table.selection()
        if selected_item:
            updated_values[3] = updated_values[3].split(' ')[0]
            table.item(selected_item, values=updated_values)
            self.logger.info(f"修改成功", alert=True)
            if 1 : #table is self.table_path_ret:
                self.on_record(table, self.table_table_ret)


    def on_record(self, table, exp_table=None):
        """右键菜单 - 记录功能"""
        path_name = ''
        selected_item = table.selection()
        if selected_item:
            order_info = self.handle_table_item(table,selected_item)
            order_info[-1] = str(order_info[-1]).split(' ')[0]
            tags = table.item(selected_item, "tags")  # 获取该行的标签
            if "clickable" in tags:  # 确保是可点击的路径
                path_name = order_info[0]
                order_info[0] = tags[1]  # 提取路径（标签中的第二个值）
            self.handle_record(order_info)
            table.selection_remove(selected_item)
            if table is self.table_path_ret:
                order_info[0] = path_name
                item_id = exp_table.insert("", "end", values=order_info)
                if path_name:
                    exp_table.item(item_id, tags=("clickable", tags[1]))
                table.delete(selected_item)
                self.logger.debug(f"已更新表格")
                self.adjust_table_height(exp_table)
                self.adjust_table_height(table)
              

    def adjust_table_height(self, table):
        """根据表格内容动态调整高度"""
        # 获取表格当前的行数
        current_rows = len(table.get_children())
        # 设置表格高度为当前行数，最小高度为1
        table.configure(height=max(current_rows, 1))


    def handle_record(self, values):
        """槽函数：处理记录跳转"""
        self.logger.debug(f"记录: {values}")
        if str(values[1]) == "":
            self.logger.error(f"订单号不能为空", alert=True)
            return
        # 在这里实现记录跳转逻辑
        if hasattr(self.app, "data_manager"):
            self.app.data_manager.insert_data_to_table([str(values[1]), str(values[2]), str(values[3]), str(values[0])])


    def on_delete(self, table):
        """右键菜单 - 删除功能"""
        selected_item = table.selection()
        if selected_item:
            # 获取选中行的数据
            order_info = self.handle_table_item(table,selected_item)
            # item_data = table.item(selected_item)
            # values = item_data["values"]  # 获取行的所有值
            order_number = order_info[1]  # 第二列是订单号 (order_number)
            
            # 删除选中行
            table.delete(selected_item)
            if order_number:
                self.app.data_manager.delete_data_from_table(order_number)
            self.adjust_table_height(table)
            
            # 记录日志，包含 order_number
            self.logger.info(f"删除成功，订单号: {order_number}", alert=True)


    def center_sub_window(self, window, parent):
        """将窗口居中显示于父窗口"""
        # window.update_idletasks()  # 更新窗口信息
        width = int(window.winfo_width() * self.scale_factor)  # 窗口宽度放大
        height = int(window.winfo_height() * self.scale_factor)  # 窗口高度放大

        # 获取父窗口的位置和尺寸
        main_x = parent.winfo_x()  # 父窗口的 x 坐标
        main_y = parent.winfo_y()  # 父窗口的 y 坐标
        main_width = parent.winfo_width()  # 父窗口的宽度
        main_height = parent.winfo_height()  # 父窗口的高度

        # 计算弹窗的位置
        x = main_x + (main_width - width) // 2  # 弹窗的 x 坐标
        y = main_y + (main_height - height) // 2  # 弹窗的 y 坐标
        # 设置弹窗的位置
        window.geometry(f"+{x}+{y}")


class ModifyData:
    def __init__(self, parent, app, initial_values,tags, callback):
        """
        修改窗口
        :param parent: 父窗口
        :param initial_values: 初始值列表 [路径, 订单号, 物料号, 价格]
        :param callback: 回调函数，用于更新表格行
        """
        self.parent = parent
        self.app = app
        self.scale_factor = SCALE_FACTOR  # 缩放比例
        self.initial_values = initial_values
        self.tags = tags
        self.callback = callback


    def on_confirm_save(self):
        """确认修改并调用回调函数"""
        updated_values = []
        updated_values.append(self.initial_values[0])
        for entry in self.entries:
            updated_values.append(entry.get())
        self.callback(updated_values)
        updated_values[0] = self.tags
        # 保存订单数据
        if str(updated_values[1]) == "":
            self.logger.error(f"订单号不能为空", alert=True)
            return
        # 在这里实现记录跳转逻辑
        if hasattr(self.app, "data_manager"):
            self.app.data_manager.insert_data_to_table([str(updated_values[1]), str(updated_values[2]), str(updated_values[3]), str(updated_values[0])])
        # self.modify_window.destroy()


    def center_sub_window(self, window, parent):
        """将窗口居中显示于父窗口"""
        window.update_idletasks()  # 更新窗口信息
        width = window.winfo_width()  # 获取弹窗宽度
        height = window.winfo_height()  # 获取弹窗高度

        # 获取父窗口的位置和尺寸
        main_x = parent.winfo_x()  # 父窗口的 x 坐标
        main_y = parent.winfo_y()  # 父窗口的 y 坐标
        main_width = parent.winfo_width()  # 父窗口的宽度
        main_height = parent.winfo_height()  # 父窗口的高度

        # 计算弹窗的位置
        x = main_x + (main_width - width) // 2  # 弹窗的 x 坐标
        y = main_y + (main_height - height) // 2  # 弹窗的 y 坐标
        # 设置弹窗的位置
        window.geometry(f"+{x}+{y}")


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("800x600")
    root.title("主窗口")

    # 示例数据
    ret_dict = {
        "table_ret": [
            {"order_number": "001", "path": "C:/Users/LYF/Desktop/ldh/123/file-assistant-V1/my_test.txt", "material": "", "price": ""},
            {"order_number": "002", "path": "C:/Users/LYF/Desktop/ldh/123/file-assistant-V1/my_test.txt", "material": "", "price": ""},
        ],
        "path_ret": [
            {"order_number": "003", "path": "C:/Users/LYF/Desktop/ldh/123/file-assistant-V1/my_test.txt", "material": "", "price": ""},
        ],
        "less_orders": ["004", "005"],
    }

    # 模拟 App 对象
    class MockApp:
        def __init__(self):
            self.logger = self.MockLogger()

        class MockLogger:
            def debug(self, message, alert=True):
                """模拟 debug 日志记录"""
                print(f"[DEBUG] {message}")

            def info(self, message, alert=True):
                """模拟 info 日志记录"""
                print(f"[INFO] {message}")

            def warning(self, message, alert=True):
                """模拟 warning 日志记录"""
                print(f"[WARNING] {message}")

            def error(self, message, alert=True):
                """模拟 error 日志记录"""
                print(f"[ERROR] {message}")

        class ButtonManager:
            def open_files_with_system_tools(self, paths):
                print(f"尝试打开文件: {paths}")
            def handle_divide_click(self,entry):
                print(f"尝试计算价格: {entry.get()}")

        button_manager = ButtonManager()

        class DataManager:
            def insert_data_to_table(self, data):
                print(f"记录数据到表: {data}")

        data_manager = DataManager()

    app = MockApp()

    # 打开搜索结果窗口
    SearchResult(root, app, ret_dict)

    root.mainloop()