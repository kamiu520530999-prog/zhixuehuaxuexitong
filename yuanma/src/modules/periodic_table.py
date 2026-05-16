"""
模块3: 交互式元素周期表
功能：前20号元素周期表视图、元素详情弹窗、搜索功能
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


# 元素类别对应的颜色
CATEGORY_COLORS = {
    "金属": "#90caf9",        # 浅蓝
    "非金属": "#ffcc80",      # 浅橙
    "稀有气体": "#ce93d8",    # 浅紫
}

CATEGORY_BORDER_COLORS = {
    "金属": "#1565c0",
    "非金属": "#e65100",
    "稀有气体": "#6a1b9a",
}


class PeriodicTableModule(ttk.Frame):
    """交互式元素周期表模块"""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.elements = []
        self.load_elements()
        self.setup_ui()

    def load_elements(self):
        """加载元素数据"""
        try:
            with open(get_data_path('elements.json'), 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.elements = data.get('elements', [])
        except Exception as e:
            self.elements = []
            print(f"加载元素数据失败: {e}")

    def setup_ui(self):
        """设置界面"""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # ===== 顶部工具栏 =====
        toolbar = ttk.Frame(self)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))

        ttk.Label(toolbar, text="🔍 搜索元素（名称/符号/原子序数）：",
                  font=("Microsoft YaHei", 10)).pack(side=tk.LEFT, padx=(0, 5))

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, font=("Microsoft YaHei", 11), width=25)
        search_entry.pack(side=tk.LEFT, padx=5)
        search_entry.bind("<Return>", lambda e: self.search_element())

        ttk.Button(toolbar, text="搜索", command=self.search_element).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="显示全部", command=self.show_all_elements).pack(side=tk.LEFT, padx=5)

        # 图例
        legend_frame = ttk.Frame(toolbar)
        legend_frame.pack(side=tk.RIGHT, padx=20)
        for cat, color in CATEGORY_COLORS.items():
            lbl = tk.Label(legend_frame, text=f"  {cat}  ", bg=color, font=("Microsoft YaHei", 9),
                           relief="solid", borderwidth=1)
            lbl.pack(side=tk.LEFT, padx=5)

        # ===== 周期表主体（前20号元素，4行排列） =====
        table_frame = ttk.LabelFrame(self, text="元素周期表（前20号元素 - 初中化学教学视图）", padding=10)
        table_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")

        # 周期表排列：前20号元素按周期和族排列
        # 第1周期: H(1), He(2)                    -> 族1, 族18
        # 第2周期: Li(3), Be(4), B(5)~Ne(10)      -> 族1, 族2, 族13~18
        # 第3周期: Na(11), Mg(12), Al(13)~Ar(18)  -> 族1, 族2, 族13~18
        # 第4周期: K(19), Ca(20)                   -> 族1, 族2

        # 我们用网格布局模拟周期表
        # 列: 1, 2, 3~12(过渡,跳过), 13, 14, 15, 16, 17, 18
        # 实际上为了初中教学简洁，我们使用4行 × 8列的简化排列

        # 标题行
        header_frame = ttk.Frame(table_frame)
        header_frame.pack(fill=tk.X, pady=(0, 5))
        headers = ["ⅠA", "ⅡA", "ⅢA", "ⅣA", "ⅤA", "ⅥA", "ⅦA", "ⅧA"]
        for i, h in enumerate(headers):
            ttk.Label(header_frame, text=h, font=("Microsoft YaHei", 9, "bold"),
                     width=10, anchor="center").grid(row=0, column=i, padx=2)

        # 元素网格
        self.grid_frame = ttk.Frame(table_frame)
        self.grid_frame.pack(fill=tk.BOTH, expand=True)

        self.element_buttons = {}
        self.create_periodic_grid()

        # ===== 下方：元素列表 =====
        list_frame = ttk.LabelFrame(self, text="元素列表（点击查看详情）", padding=5)
        list_frame.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # 创建可滚动列表
        scroll_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL)
        scroll_x.grid(row=1, column=0, sticky="ew")

        columns = ("number", "symbol", "name", "mass", "category", "valence", "uses")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings",
                                  yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set,
                                  height=8)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # 设置列标题
        self.tree.heading("number", text="原子序数")
        self.tree.heading("symbol", text="符号")
        self.tree.heading("name", text="名称")
        self.tree.heading("mass", text="相对原子质量")
        self.tree.heading("category", text="类别")
        self.tree.heading("valence", text="常见化合价")
        self.tree.heading("uses", text="初中常见用途")

        self.tree.column("number", width=60, anchor="center")
        self.tree.column("symbol", width=60, anchor="center")
        self.tree.column("name", width=80, anchor="center")
        self.tree.column("mass", width=100, anchor="center")
        self.tree.column("category", width=80, anchor="center")
        self.tree.column("valence", width=100, anchor="center")
        self.tree.column("uses", width=400, anchor="w")

        # 绑定双击事件
        self.tree.bind("<Double-1>", self.on_tree_double_click)

        # 填充列表
        self.populate_tree(self.elements)

    def create_periodic_grid(self):
        """创建周期表网格（前20号元素）"""
        # 清除旧按钮
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        self.element_buttons = {}

        # 前20号元素按周期/族排列
        # 使用简化排列：每周期一行，按族的顺序
        layout = [
            # 第1周期
            [(1, 0, "H"), None, None, None, None, None, None, (2, 7, "He")],
            # 第2周期
            [(3, 0, "Li"), (4, 1, "Be"), (5, 2, "B"), (6, 3, "C"), (7, 4, "N"), (8, 5, "O"), (9, 6, "F"), (10, 7, "Ne")],
            # 第3周期
            [(11, 0, "Na"), (12, 1, "Mg"), (13, 2, "Al"), (14, 3, "Si"), (15, 4, "P"), (16, 5, "S"), (17, 6, "Cl"), (18, 7, "Ar")],
            # 第4周期（仅前两个）
            [(19, 0, "K"), (20, 1, "Ca"), None, None, None, None, None, None],
        ]

        for row_idx, row in enumerate(layout):
            for col_idx, item in enumerate(row):
                if item is None:
                    continue
                number, col, symbol = item
                elem = self.find_element(number)
                if elem:
                    self.create_element_button(row_idx, col, elem)

    def create_element_button(self, row, col, elem):
        """创建一个元素按钮"""
        category = elem.get('category', '未知')
        bg_color = CATEGORY_COLORS.get(category, "#e0e0e0")
        border_color = CATEGORY_BORDER_COLORS.get(category, "#999")
        number = elem['number']

        # 创建按钮框架（用于边框效果）
        btn = tk.Frame(self.grid_frame, bg=border_color, padx=1, pady=1)
        btn.grid(row=row, column=col, padx=3, pady=3, sticky="nsew")

        inner = tk.Frame(btn, bg=bg_color, padx=5, pady=5)
        inner.pack(fill=tk.BOTH, expand=True)

        # 原子序数（左上）
        tk.Label(inner, text=str(number), bg=bg_color, font=("Consolas", 9),
                foreground="#555").pack(anchor="nw")

        # 元素符号（居中，大号）
        tk.Label(inner, text=elem['symbol'], bg=bg_color, font=("Consolas", 16, "bold")).pack()

        # 元素名称（下方）
        tk.Label(inner, text=elem['name'], bg=bg_color, font=("Microsoft YaHei", 9)).pack()

        # 相对原子质量
        mass_str = f"{elem['mass']:.1f}" if isinstance(elem['mass'], float) else str(elem['mass'])
        tk.Label(inner, text=mass_str, bg=bg_color, font=("Consolas", 8),
                foreground="#666").pack()

        # 绑定点击事件
        for widget in [btn, inner] + inner.winfo_children():
            widget.bind("<Button-1>", lambda e, el=elem: self.show_element_detail(el))
            widget.bind("<Enter>", lambda e, b=btn: b.config(bg="#ffd54f"))
            widget.bind("<Leave>", lambda e, b=btn, c=border_color: b.config(bg=c))

        self.element_buttons[number] = btn

    def find_element(self, number):
        """根据原子序数查找元素"""
        for elem in self.elements:
            if elem['number'] == number:
                return elem
        return None

    def find_element_by_symbol(self, symbol):
        """根据符号查找元素"""
        for elem in self.elements:
            if elem['symbol'].upper() == symbol.upper():
                return elem
        return None

    def find_element_by_name(self, name):
        """根据名称查找元素"""
        for elem in self.elements:
            if elem['name'] == name or elem.get('pinyin', '') == name.lower():
                return elem
        return None

    def show_element_detail(self, elem):
        """显示元素详情弹窗"""
        dialog = tk.Toplevel(self)
        dialog.title(f"元素详情 - {elem['name']} ({elem['symbol']})")
        dialog.geometry("500x550")
        dialog.transient(self)
        dialog.grab_set()
        dialog.resizable(False, False)

        # 设置弹窗居中
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - dialog.winfo_width()) // 2
        y = (dialog.winfo_screenheight() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # 头部 - 元素卡片
        header = tk.Frame(dialog, bg="#1a365d", height=120)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        category = elem.get('category', '未知')
        cat_color = CATEGORY_COLORS.get(category, "#e0e0e0")

        left_frame = tk.Frame(header, bg="#1a365d")
        left_frame.pack(side=tk.LEFT, padx=20, pady=15)

        # 原子序数
        tk.Label(left_frame, text=f"No. {elem['number']}", bg="#1a365d",
                fg="white", font=("Consolas", 12)).pack(anchor="w")

        # 元素符号
        tk.Label(left_frame, text=elem['symbol'], bg="#1a365d",
                fg="white", font=("Consolas", 36, "bold")).pack(anchor="w")

        right_frame = tk.Frame(header, bg="#1a365d")
        right_frame.pack(side=tk.RIGHT, padx=20, pady=20)

        # 名称
        tk.Label(right_frame, text=elem['name'], bg="#1a365d",
                fg="white", font=("Microsoft YaHei", 22, "bold")).pack(anchor="e")

        # 类别标签
        cat_lbl = tk.Label(right_frame, text=f"  {category}  ", bg=cat_color,
                          fg="black", font=("Microsoft YaHei", 10),
                          relief="solid", borderwidth=1)
        cat_lbl.pack(anchor="e", pady=5)

        # 内容区域
        content = tk.Frame(dialog, padx=20, pady=15)
        content.pack(fill=tk.BOTH, expand=True)

        # 基本信息
        info_items = [
            ("相对原子质量", f"{elem['mass']}"),
            ("原子序数", elem['number']),
            ("电子层排布", elem.get('electron_config', '未知')),
            ("常见化合价", elem.get('valence', '未知')),
        ]

        for title, value in info_items:
            frame = tk.Frame(content)
            frame.pack(fill=tk.X, pady=3)
            tk.Label(frame, text=f"{title}：", font=("Microsoft YaHei", 10, "bold"),
                    width=12, anchor="e").pack(side=tk.LEFT)
            tk.Label(frame, text=str(value), font=("Consolas" if isinstance(value, str) and any(c.isdigit() for c in value) else "Microsoft YaHei", 10),
                    wraplength=380, justify=tk.LEFT).pack(side=tk.LEFT, padx=5)

        # 分隔线
        ttk.Separator(content, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        # 物理性质
        tk.Label(content, text="物理性质", font=("Microsoft YaHei", 11, "bold"),
                fg="#1565c0").pack(anchor="w")
        phys_text = elem.get('physical', '暂无数据')
        tk.Label(content, text=phys_text, font=("Microsoft YaHei", 9),
                wraplength=460, justify=tk.LEFT).pack(anchor="w", pady=3)

        # 化学性质
        tk.Label(content, text="化学性质", font=("Microsoft YaHei", 11, "bold"),
                fg="#1565c0").pack(anchor="w", pady=(8, 0))
        chem_text = elem.get('chemical', '暂无数据')
        tk.Label(content, text=chem_text, font=("Microsoft YaHei", 9),
                wraplength=460, justify=tk.LEFT).pack(anchor="w", pady=3)

        # 初中用途
        tk.Label(content, text="初中化学常见用途", font=("Microsoft YaHei", 11, "bold"),
                fg="#2e7d32").pack(anchor="w", pady=(8, 0))
        uses_text = elem.get('uses', '暂无数据')
        tk.Label(content, text=uses_text, font=("Microsoft YaHei", 9),
                wraplength=460, justify=tk.LEFT).pack(anchor="w", pady=3)

        # 关闭按钮
        ttk.Button(dialog, text="关闭", command=dialog.destroy).pack(pady=10)

    def populate_tree(self, elements):
        """填充树形列表"""
        # 清空
        for item in self.tree.get_children():
            self.tree.delete(item)

        # 填充
        for elem in elements:
            mass_display = f"{elem['mass']:.2f}" if isinstance(elem['mass'], float) else str(elem['mass'])
            self.tree.insert("", tk.END, values=(
                elem['number'],
                elem['symbol'],
                elem['name'],
                mass_display,
                elem.get('category', ''),
                elem.get('valence', ''),
                elem.get('uses', '')[:50] + "..." if len(elem.get('uses', '')) > 50 else elem.get('uses', '')
            ))

    def search_element(self):
        """搜索元素"""
        query = self.search_var.get().strip()
        if not query:
            self.show_all_elements()
            return

        results = []

        # 尝试按原子序数搜索
        try:
            num = int(query)
            elem = self.find_element(num)
            if elem:
                results.append(elem)
        except ValueError:
            pass

        # 按符号搜索
        if not results:
            elem = self.find_element_by_symbol(query)
            if elem:
                results.append(elem)

        # 按名称搜索
        if not results:
            for elem in self.elements:
                if query in elem['name'] or query.lower() in elem.get('pinyin', '').lower():
                    results.append(elem)

        if results:
            self.populate_tree(results)
            if len(results) == 1:
                self.show_element_detail(results[0])
        else:
            messagebox.showinfo("搜索结果", f"未找到与 '{query}' 匹配的元素")
            self.populate_tree(self.elements)

    def show_all_elements(self):
        """显示所有元素"""
        self.search_var.set("")
        self.populate_tree(self.elements)

    def on_tree_double_click(self, event):
        """树形列表双击事件"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            if values:
                number = int(values[0])
                elem = self.find_element(number)
                if elem:
                    self.show_element_detail(elem)
