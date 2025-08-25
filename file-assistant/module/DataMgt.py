import json
import os, sys
import time
from os import scandir
import sqlite3


class DataManager:
    """数据管理类：负责加载、保存、更新数据"""
    def __init__(self, parent, app, table_file="lc_table.db", path_file="lc_path.db", cfg_file="lc_cfg.json"):
        self.parent = parent
        self.app = app
        self.logger = self.app.logger
        exe_dir = self.get_executable_dir()
        os.chdir(exe_dir)
        self.table_file = table_file
        self.path_file = path_file
        self.cfg_file = cfg_file
        self.cfg = self.read_cfg_from_file()
        self.remote_path = self.cfg['remote_path']
        self.tex = self.cfg['tex']
        self.match_times = self.cfg['match_records']
        self.init_table_db()

    def get_executable_dir(self):
        """
        获取 .exe 文件所在的目录。
        如果是普通脚本运行，则返回当前工作目录。
        """
        if getattr(sys, 'frozen', False):
            # 打包后的程序运行时，使用 sys.executable 获取 .exe 文件路径
            return os.path.dirname(sys.executable)
        else:
            # 普通脚本运行时，使用当前工作目录
            return os.getcwd()

    def read_cfg_from_file(self):
        """从配置文件中读取上次保存远程的路径"""
        cfg = {'remote_path': os.getcwd(), 'tex':1.13, 'match_records':0}
        try:
            if os.path.exists(self.cfg_file):
                with open(self.cfg_file, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
            else:
                with open(self.cfg_file, "w", encoding="utf-8") as f:
                    json.dump(cfg, f)  # 初始化字典
        except Exception as e:
            self.logger.error(f"读取配置文件失败: {e}", alert=True)
        return cfg

    def save_cfg_to_file(self, item, value):
        """将路径保存到配置文件"""
        self.cfg[item] = value
        with open(self.cfg_file, "w", encoding="utf-8") as f:
            json.dump(self.cfg, f)
        self.logger.debug(f"已保存 {item}, {value} 到文件 {self.cfg_file}")

    def normalize_path(self, user_path):
        """规范化用户输入的路径"""
        normalized_path = os.path.normpath(user_path)
        if normalized_path.startswith("\\\\"):
            return normalized_path
        return os.path.abspath(normalized_path)
    
    def save_remote_paths_to_db(self, remote_file_path):
        """
        将文件路径保存到 SQLite 数据库中。
        每次调用时先清空原有的 files 表。
        """
        try:
            file_cnt = 0
            dir_cnt = 0
            start_time = time.time()
            conn = sqlite3.connect(self.path_file)
            cursor = conn.cursor()

            # 清空表
            cursor.execute("DROP TABLE IF EXISTS files")
            conn.commit()

            # 创建表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS files (
                    file_name TEXT,
                    path TEXT
                )
            """)
            conn.commit()

            def scan_recursive(path):
                nonlocal file_cnt, dir_cnt
                try:
                    with scandir(path) as it:
                        for entry in it:
                            if entry.is_dir(follow_symlinks=False):
                                dir_cnt += 1
                                yield from scan_recursive(entry.path)
                            else:
                                file_cnt += 1
                                yield entry.name, entry.path
                except Exception as e:
                    self.logger.critical(f"访问出错: {path} - {str(e)}")
                    return

            # 插入数据
            for file_name, absolute_path in scan_recursive(remote_file_path):
                cursor.execute("INSERT INTO files (file_name, path) VALUES (?, ?)", (file_name, absolute_path))
            conn.commit()
            conn.close()

            elapsed_time = round(time.time() - start_time, 2)
            self.logger.debug(f"file_cnt:{file_cnt}, dir_cnt:{dir_cnt}")
            self.logger.info(f"已保存远程路径，耗时 {elapsed_time} 秒", alert=True)
        except Exception as e:
            self.logger.error(f"保存远程路径到数据库失败: {e}", alert=True)
        finally:
            return [file_cnt, dir_cnt]

    def search_file_from_db(self, order_nums: list):
        """
        从 SQLite 数据库中查找包含采购订单号的文件名，返回所有匹配的路径。
        """
        path_ret = []
        match_order = []
        try:
            start_time = time.time()
            conn = sqlite3.connect(self.path_file)
            cursor = conn.cursor()

            if not order_nums:
                self.logger.warning("输入的采购订单号列表为空，无法执行查询", alert=True)
                return False, []

            # 构建多个 LIKE 条件
            placeholders = " OR ".join(["file_name LIKE ? ESCAPE '\\'" for _ in order_nums])
            query = f"SELECT file_name, path FROM files WHERE {placeholders}"

            # 构建参数列表
            params = [f"%{order_num}%" for order_num in order_nums]

            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            elapsed_time = round(time.time() - start_time, 2)
            self.logger.info(f"查找到 {len(results)} 记录，耗时 {elapsed_time} 秒", alert=True)

            # 调整返回结果的结构
            path_ret = [
                {
                    "order_number": order_num,
                    "path": path,
                    "material": "",
                    "price": "",
                }
                for file_name, path in results
                for order_num in order_nums
                if order_num in file_name
            ]
            match_order = [row[0].rsplit('.', 1)[0] for row in results]  # 文件名列表
        except Exception as e:
            self.logger.error(f"查找文件失败: {e}", alert=True)
        finally:
            self.match_times += 1
            self.save_cfg_to_file("match_records", self.match_times)
            return path_ret, match_order

    def init_table_db(self):
        """
        创建 orders 表（如果不存在）。
        """
        try:
            conn = sqlite3.connect(self.table_file)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_number TEXT PRIMARY KEY,
                    material TEXT,
                    price TEXT,
                    path TEXT
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            self.logger.error(f"init table db fail: {e}", alert=True)

    def insert_data_to_table(self, data):
        """
        添加一条订单记录。
        如果订单号已存在，则更新记录。
        """
        order_number, material_number, price, path = data
        try:
            if os.path.exists(self.table_file) is False:
                self.init_table_db()
            conn = sqlite3.connect(self.table_file)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO orders (order_number, material, price, path)
                VALUES (?, ?, ?, ?)
            """, (order_number, material_number, price, path))
            conn.commit()
            # 验证插入/更新是否成功
            cursor.execute("SELECT COUNT(*) FROM orders WHERE order_number = ?", (order_number,))
            count = cursor.fetchone()[0]
            if count > 0:
                self.logger.info(f"订单 {order_number} 已添加/更新", alert=True)
            else:
                self.logger.warning(f"订单 {order_number} 添加/更新失败", alert=True)
        except Exception as e:
            self.logger.error(f"添加订单失败: {e}", alert=True)
        finally:
            conn.close()

    def delete_data_from_table(self, order_number):
        """
        根据订单号删除一条记录。
        """
        try:
            conn = sqlite3.connect(self.table_file)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM orders WHERE order_number = ?", (order_number,))
            conn.commit()
            # 强制同步文件系统（避免文件系统延迟）
            conn.execute("PRAGMA synchronous = FULL;")
            self._sync_database_file()

            # 验证删除是否成功
            cursor.execute("SELECT COUNT(*) FROM orders WHERE order_number = ?", (order_number,))
            count = cursor.fetchone()[0]
            if count == 0:
                self.logger.info(f"订单 {order_number} 已删除")
            else:
                self.logger.warning(f"未找到订单 {order_number} 或删除失败", alert=True)
        except Exception as e:
            self.logger.error(f"删除订单失败: {e}", alert=True)
        finally:
            conn.close()

    def _sync_database_file(self):
        """
        强制同步 SQLite 数据库文件到磁盘。
        """
        try:
            # 打开数据库文件并强制同步
            with open(self.table_file, "rb") as f:
                os.fsync(f.fileno())
        except Exception as e:
            self.logger.warning(f"同步数据库文件失败: {e}")

    def list_orders(self, order_numbers: list):
        """
        根据订单号列表查询多条记录。
        :param order_numbers: 订单号列表，可能包含一个或多个订单号。
        :return: 包含查询结果的字典列表。如果某个订单号不存在，则不会包含该订单号的结果。
        """
        if not order_numbers:
            self.logger.warning("输入的订单号列表为空，无法执行查询", alert=True)
            return False, []
        
        if os.path.exists(self.table_file) is False:
            self.logger.info(f"data db 为空")
            return [], []

        try:
            conn = sqlite3.connect(self.table_file)
            cursor = conn.cursor()
            # 动态构建 SQL 查询
            placeholders = ", ".join(["?"] * len(order_numbers))
            query = f"SELECT * FROM orders WHERE order_number IN ({placeholders})"

            # 执行查询
            cursor.execute(query, order_numbers)
            rows = cursor.fetchall()

            # 构建结果
            table_ret = [
                {
                    "order_number": row[0],
                    "material": row[1],
                    "price": row[2],
                    "path": row[3]
                }
                for row in rows
            ]
            match_order = [row[0] for row in rows]
            self.logger.info(f"查询到 {len(table_ret)} 条订单记录")
            return table_ret, match_order
        except Exception as e:
            self.logger.error(f"查询订单失败: {e}", alert=True)
            return [], []
        finally:
            conn.close()

    def delete_table_db_file(self):
        try:
            file_path = os.path.join(os.getcwd(), self.table_file)
            if os.path.exists(file_path):
                os.remove(file_path)
                self.logger.info(f"成功删除文件: {file_path}")
        except Exception as e:
            self.logger.error(f"删除文件时出错: {e}", alert=True)

    def delete_path_db_file(self):
        try:
            file_path = os.path.join(os.getcwd(), self.path_file)
            if os.path.exists(file_path):
                os.remove(file_path)
                self.logger.info(f"成功删除文件: {file_path}")
        except Exception as e:
            self.logger.error(f"删除文件时出错: {e}", alert=True)



if __name__ == "__main__":
    # 假设有一个 Logger 类用于记录日志
    class SimpleLogger:
        def info(self, msg, alert=False):
            print(f"[INFO] {msg}")
        def warning(self, msg, alert=False):
            print(f"[WARNING] {msg}")
        def error(self, msg, alert=False):
            print(f"[ERROR] {msg}")
        def critical(self, msg, alert=False):
            print(f"[CRITICAL] {msg}")
        def debug(self, msg):
            print(f"[DEBUG] {msg}")

    # 创建一个简单的应用类，提供 logger 属性
    class App:
        def __init__(self):
            self.logger = SimpleLogger()

    # 初始化 DataManager 实例
    app = App()
    manager = DataManager(parent=None, app=app)

    # 定义目录路径
    directory = "./test_data"

    # 判断目录是否存在，如果不存在则创建
    if not os.path.exists(directory):
        os.makedirs(directory)  # 创建目录
        print(f"目录 '{directory}' 已创建。")
    else:
        print(f"目录 '{directory}' 已存在。")

    # 定义要创建的文件列表
    files = ["PO123.txt", "PO456.txt"]

    # 在目录下创建文件
    for file_name in files:
        file_path = os.path.join(directory, file_name)  # 拼接文件路径
        if not os.path.exists(file_path):  # 判断文件是否已存在
            with open(file_path, "w", encoding="utf-8") as f:
                pass
            print(f"文件 '{file_path}' 已创建。")
        else:
            print(f"文件 '{file_path}' 已存在，跳过创建。")

    # 示例 1：保存远程路径到数据库，重复调用 10 次
    remote_path = os.path.abspath("./test_data")  # 替换为实际测试目录
    db_size_before = os.path.getsize(manager.path_file) if os.path.exists(manager.path_file) else 0
    print(f"初始 path.db 文件大小: {db_size_before} 字节")
    
    for i in range(10):  # 重复调用 10 次
        manager.save_remote_paths_to_db(remote_path)
        db_size_after = os.path.getsize(manager.path_file)
        print(f"第 {i + 1} 次调用后 path.db 文件大小: {db_size_after} 字节")

    # 示例 2：从数据库中搜索文件
    order_nums = ["PO123", "PO456"]
    results, match_orders = manager.search_file_from_db(order_nums)
    print("搜索结果:", results)

    # 示例 3：插入订单数据到表中
    test_data = ("PO123", "MAT789", "100.00", "/path/to/file")
    manager.insert_data_to_table(test_data)

    # 示例 4：多次插入相同数据，验证 table.db 文件体积是否增大
    db_size_before = os.path.getsize(manager.table_file) if os.path.exists(manager.table_file) else 0
    print(f"初始 table.db 文件大小: {db_size_before} 字节")
    for _ in range(5):  # 多次插入相同数据
        manager.insert_data_to_table(("PO123", "MAT789", "100.00", "/path/to/file"))
    db_size_after = os.path.getsize(manager.table_file)
    print(f"插入后 table.db 文件大小: {db_size_after} 字节")

    # 示例 5：查询订单数据
    query_results, match_orders = manager.list_orders(["PO123", "PO999"])
    print("查询结果:", query_results)

    # 示例 6：删除订单数据
    manager.delete_data_from_table("PO123")

    # 示例 7：验证配置文件读写
    manager.save_cfg_to_file("remote_path", "/new/remote/path")
    print("当前配置:", manager.cfg)

    # 示例 8：验证配置匹配次数读写
    manager.save_cfg_to_file("match_records", 0)
    print("当前配置:", manager.cfg)
