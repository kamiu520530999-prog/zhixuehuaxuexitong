"""
模块4: 化学实验安全手册
功能：分类显示安全知识、搜索功能
"""
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys


def get_data_path(filename):
    """获取数据文件路径（支持打包后路径）"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, 'data', filename)
    return os.path.join(os.path.dirname(__file__), '..', 'data', filename)


LEVEL_COLORS = {
    "重要": "#fff3e0",      # 浅橙
    "高危": "#ffebee",      # 浅红
    "极高危": "#fce4ec",    # 更深红
    "一般": "#f5f5f5",      # 浅灰
}

LEVEL_BORDER_COLORS = {
    "重要": "#ff9800",
    "高危": "#f44336",
    "极高危": "#c62828",
    "一般": "#9e9e9e",
}


class SafetyManualModule(ttk.Frame):
    """化学实验安全手册模块"""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.categories = []
        self.safety_items = []
        self.current_category = None
        self.load_data()
        self.setup_ui()

    def load_data(self):
        """加载安全数据"""
        try:
            with open(get_data_path('safety.json'), 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.categories = data.get('categories', [])
                self.safety_items = data.get('items', [])
        except Exception as e:
            self.categories = []
            self.safety_items = []
            print(f"加载安全数据失败: {e}")

    def setup_ui(self):
        """设置界面"""
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        # ===== 顶部搜索栏 =====
        search_frame = ttk.Frame(self)
        search_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 5))

        ttk.Label(search_frame, text="🔍 搜索安全知识：",
                  font=("Microsoft YaHei", 10)).pack(side=tk.LEFT, padx=(0, 5))

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var,
                                  font=("Microsoft YaHei", 11), width=40)
        search_entry.pack(side=tk.LEFT, padx=5)
        search_entry.bind("<Return>", lambda e: self.search_safety())

        ttk.Button(search_frame, text="搜索", command=self.search_safety).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="显示全部", command=self.show_all_items).pack(side=tk.LEFT, padx=5)

        # ===== 左侧分类导航 =====
        left_frame = ttk.LabelFrame(self, text="安全知识分类", padding=5)
        left_frame.grid(row=1, column=0, padx=(10, 5), pady=5, sticky="nsew")
        left_frame.columnconfigure(0, weight=1)

        # 分类按钮
        self.category_buttons = []
        for i, cat in enumerate(self.categories):
            btn_frame = tk.Frame(left_frame, bg="#e8eaf6", padx=2, pady=2)
            btn_frame.grid(row=i, column=0, padx=5, pady=3, sticky="ew")

            btn = tk.Button(btn_frame,
                           text=f"{cat.get('icon', '')} {cat['name']}\n({cat.get('description', '')})",
                           font=("Microsoft YaHei", 10),
                           bg="#e8eaf6", activebackground="#c5cae9",
                           relief="flat", anchor="w", padx=10, pady=8,
                           command=lambda c=cat['id']: self.filter_by_category(c))
            btn.pack(fill=tk.BOTH, expand=True)
            self.category_buttons.append((btn, cat['id']))

        # "全部"按钮
        all_btn_frame = tk.Frame(left_frame, bg="#1a365d", padx=2, pady=2)
        all_btn_frame.grid(row=len(self.categories), column=0, padx=5, pady=3, sticky="ew")
        all_btn = tk.Button(all_btn_frame, text="📚 显示全部安全知识",
                           font=("Microsoft YaHei", 10, "bold"),
                           bg="#1a365d", fg="white",
                           activebackground="#2b6cb0",
                           relief="flat", padx=10, pady=8,
                           command=self.show_all_items)
        all_btn.pack(fill=tk.BOTH, expand=True)

        # ===== 右侧内容区 =====
        right_frame = ttk.Frame(self)
        right_frame.grid(row=1, column=1, padx=(5, 10), pady=5, sticky="nsew")
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)

        # 滚动条
        scroll_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL)
        scroll_y.grid(row=0, column=1, sticky="ns")

        # Canvas用于滚动
        self.canvas = tk.Canvas(right_frame, yscrollcommand=scroll_y.set, bg="#fafafa")
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scroll_y.config(command=self.canvas.yview)

        # 内容框架
        self.content_frame = tk.Frame(self.canvas, bg="#fafafa", padx=15, pady=10)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw", width=700)

        self.content_frame.bind("<Configure>", self.on_content_configure)
        self.canvas.bind("<Configure>", self.on_canvas_configure)

        # 鼠标滚轮绑定
        self.canvas.bind("<Enter>", lambda e: self.canvas.focus_set())
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

        # 初始显示全部
        self.show_all_items()

    def on_content_configure(self, event=None):
        """内容框架大小变化时更新scrollregion"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def on_canvas_configure(self, event=None):
        """Canvas大小变化时更新窗口宽度"""
        if event:
            self.canvas.itemconfig(self.canvas_window, width=event.width)

    def on_mousewheel(self, event):
        """鼠标滚轮事件"""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def clear_content(self):
        """清空内容"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def create_safety_card(self, item):
        """创建安全知识卡片"""
        level = item.get('level', '一般')
        bg_color = LEVEL_COLORS.get(level, "#f5f5f5")
        border_color = LEVEL_BORDER_COLORS.get(level, "#9e9e9e")

        # 获取分类名称
        cat_name = ""
        for cat in self.categories:
            if cat['id'] == item.get('category', ''):
                cat_name = cat.get('icon', '') + " " + cat['name']
                break

        card = tk.Frame(self.content_frame, bg=bg_color, padx=10, pady=10,
                       relief="solid", borderwidth=1, highlightbackground=border_color,
                       highlightthickness=1)
        card.pack(fill=tk.X, pady=5, padx=5)

        # 标题行
        header = tk.Frame(card, bg=bg_color)
        header.pack(fill=tk.X)

        # 标题
        title_lbl = tk.Label(header, text=item['title'], font=("Microsoft YaHei", 12, "bold"),
                            bg=bg_color, fg="#1a365d")
        title_lbl.pack(side=tk.LEFT)

        # 级别标签
        level_lbl = tk.Label(header, text=f"  {level}  ", font=("Microsoft YaHei", 8),
                            bg=border_color, fg="white" if level in ["高危", "极高危"] else "#333")
        level_lbl.pack(side=tk.RIGHT, padx=5)

        # 分类
        if cat_name:
            cat_lbl = tk.Label(card, text=cat_name, font=("Microsoft YaHei", 9),
                              bg=bg_color, fg="#666")
            cat_lbl.pack(anchor="w", pady=(3, 0))

        # 分隔线
        sep = tk.Frame(card, bg=border_color, height=1)
        sep.pack(fill=tk.X, pady=5)

        # 内容
        content_lbl = tk.Label(card, text=item['content'], font=("Microsoft YaHei", 10),
                              bg=bg_color, wraplength=650, justify=tk.LEFT,
                              anchor="w")
        content_lbl.pack(fill=tk.X, pady=3)

    def show_all_items(self):
        """显示所有安全知识"""
        self.search_var.set("")
        self.current_category = None
        self.highlight_category_button(None)
        self.clear_content()

        tk.Label(self.content_frame, text="📚 全部安全知识",
                font=("Microsoft YaHei", 14, "bold"),
                bg="#fafafa", fg="#1a365d").pack(anchor="w", pady=(0, 10))

        # 统计
        total = len(self.safety_items)
        tk.Label(self.content_frame, text=f"共 {total} 条安全知识",
                font=("Microsoft YaHei", 10),
                bg="#fafafa", fg="#666").pack(anchor="w", pady=(0, 10))

        for item in self.safety_items:
            self.create_safety_card(item)

        self.on_content_configure()

    def filter_by_category(self, category_id):
        """按分类过滤"""
        self.search_var.set("")
        self.current_category = category_id
        self.highlight_category_button(category_id)
        self.clear_content()

        # 获取分类信息
        cat_info = None
        for cat in self.categories:
            if cat['id'] == category_id:
                cat_info = cat
                break

        if cat_info:
            tk.Label(self.content_frame,
                    text=f"{cat_info.get('icon', '')} {cat_info['name']}",
                    font=("Microsoft YaHei", 14, "bold"),
                    bg="#fafafa", fg="#1a365d").pack(anchor="w", pady=(0, 5))
            tk.Label(self.content_frame, text=cat_info.get('description', ''),
                    font=("Microsoft YaHei", 10),
                    bg="#fafafa", fg="#666").pack(anchor="w", pady=(0, 10))

        filtered = [item for item in self.safety_items if item.get('category') == category_id]

        if not filtered:
            tk.Label(self.content_frame, text="该分类下暂无安全知识",
                    font=("Microsoft YaHei", 11),
                    bg="#fafafa", fg="#999").pack(pady=20)
        else:
            for item in filtered:
                self.create_safety_card(item)

        self.on_content_configure()

    def search_safety(self):
        """搜索安全知识"""
        query = self.search_var.get().strip().lower()
        if not query:
            self.show_all_items()
            return

        self.highlight_category_button(None)
        self.clear_content()

        tk.Label(self.content_frame,
                text=f'🔍 搜索结果: "{query}"',
                font=("Microsoft YaHei", 14, "bold"),
                bg="#fafafa", fg="#1a365d").pack(anchor="w", pady=(0, 10))

        results = []
        for item in self.safety_items:
            if (query in item['title'].lower() or
                query in item['content'].lower() or
                query in item.get('category', '').lower()):
                results.append(item)

        if results:
            tk.Label(self.content_frame, text=f"找到 {len(results)} 条相关安全知识",
                    font=("Microsoft YaHei", 10),
                    bg="#fafafa", fg="#2e7d32").pack(anchor="w", pady=(0, 10))
            for item in results:
                self.create_safety_card(item)
        else:
            tk.Label(self.content_frame, text=f"未找到与 '{query}' 匹配的安全知识",
                    font=("Microsoft YaHei", 11),
                    bg="#fafafa", fg="#999").pack(pady=20)

        self.on_content_configure()

    def highlight_category_button(self, category_id):
        """高亮选中的分类按钮"""
        for btn, cid in self.category_buttons:
            if cid == category_id:
                btn.config(bg="#c5cae9", font=("Microsoft YaHei", 10, "bold"))
            else:
                btn.config(bg="#e8eaf6", font=("Microsoft YaHei", 10))
