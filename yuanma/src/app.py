"""
智学化学 - AI化学智能辅导系统
主应用框架：窗口、导航、状态栏
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime

from .modules.equation_balancer import EquationBalancerModule
from .modules.calculator import CalculatorModule
from .modules.periodic_table import PeriodicTableModule
from .modules.safety_manual import SafetyManualModule
from .modules.ai_tutor import AITutorModule


# ===== 配色方案 =====
COLORS = {
    "bg_main": "#f0f4f8",
    "nav_bg": "#1a365d",
    "nav_hover": "#2b6cb0",
    "nav_active": "#2c5282",
    "btn_primary": "#2b6cb0",
    "btn_accent": "#38a169",
    "text_primary": "#1a202c",
    "text_secondary": "#4a5568",
    "text_light": "#a0aec0",
    "border": "#e2e8f0",
    "white": "#ffffff",
}


class ChemistryAITutorApp:
    """智学化学主应用"""

    def __init__(self, root):
        self.root = root
        self.root.title("智学化学 - AI化学智能辅导系统")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        # 设置主题色
        self.setup_styles()

        # 主容器
        self.main_container = tk.Frame(self.root, bg=COLORS["bg_main"])
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # 创建界面组件
        self.create_header()
        self.create_nav_sidebar()
        self.create_content_area()
        self.create_status_bar()

        # 默认显示第一个模块
        self.show_module(0)

        # 更新时间
        self.update_time()

    def setup_styles(self):
        """设置ttk样式"""
        style = ttk.Style()
        style.theme_use('clam')

        # 全局字体
        style.configure('.', font=('Microsoft YaHei', 10))

        # Notebook样式
        style.configure('TNotebook', background=COLORS["bg_main"])
        style.configure('TNotebook.Tab', font=('Microsoft YaHei', 10), padding=[15, 5])
        style.map('TNotebook.Tab',
                  background=[('selected', COLORS['btn_primary']), ('!selected', COLORS['white'])],
                  foreground=[('selected', COLORS['white']), ('!selected', COLORS['text_primary'])])

        # 按钮样式
        style.configure('TButton', font=('Microsoft YaHei', 10))
        style.configure('Primary.TButton', font=('Microsoft YaHei', 10, 'bold'),
                       foreground=COLORS['white'], background=COLORS['btn_primary'])

        # 标签框架
        style.configure('TLabelframe', background=COLORS['bg_main'])
        style.configure('TLabelframe.Label', font=('Microsoft YaHei', 11, 'bold'),
                       foreground=COLORS['text_primary'])

        # 树形视图
        style.configure('Treeview', font=('Microsoft YaHei', 10), rowheight=25)
        style.configure('Treeview.Heading', font=('Microsoft YaHei', 10, 'bold'),
                       foreground=COLORS['text_primary'])
        style.map('Treeview', background=[('selected', COLORS['btn_primary'])])

        # 输入框
        style.configure('TEntry', font=('Microsoft YaHei', 10))

    def create_header(self):
        """创建顶部标题栏"""
        header = tk.Frame(self.main_container, bg=COLORS["nav_bg"], height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        # 标题
        title_lbl = tk.Label(header, text="智学化学",
                            font=("Microsoft YaHei", 18, "bold"),
                            bg=COLORS["nav_bg"], fg=COLORS["white"])
        title_lbl.pack(side=tk.LEFT, padx=20, pady=5)

        subtitle_lbl = tk.Label(header, text="AI化学智能辅导系统",
                               font=("Microsoft YaHei", 11),
                               bg=COLORS["nav_bg"], fg="#90cdf4")
        subtitle_lbl.pack(side=tk.LEFT, padx=(0, 20), pady=5)

        # 时间显示
        self.time_label = tk.Label(header, text="",
                                  font=("Consolas", 11),
                                  bg=COLORS["nav_bg"], fg="#a0aec0")
        self.time_label.pack(side=tk.RIGHT, padx=20, pady=5)

    def create_nav_sidebar(self):
        """创建左侧导航栏"""
        self.nav_frame = tk.Frame(self.main_container, bg=COLORS["nav_bg"], width=200)
        self.nav_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.nav_frame.pack_propagate(False)

        # 导航项
        self.nav_items = [
            {"text": "化学方程式配平", "icon": "⚗️", "module": EquationBalancerModule},
            {"text": "化学计算工具箱", "icon": "🧮", "module": CalculatorModule},
            {"text": "元素周期表", "icon": "🔬", "module": PeriodicTableModule},
            {"text": "实验安全手册", "icon": "🛡️", "module": SafetyManualModule},
            {"text": "AI化学问答", "icon": "🤖", "module": AITutorModule},
        ]

        self.nav_buttons = []
        for i, item in enumerate(self.nav_items):
            btn = tk.Button(self.nav_frame,
                           text=f"  {item['icon']}  {item['text']}",
                           font=("Microsoft YaHei", 11),
                           bg=COLORS["nav_bg"], fg=COLORS["white"],
                           activebackground=COLORS["nav_hover"],
                           activeforeground=COLORS["white"],
                           relief="flat", anchor="w", padx=20, pady=12,
                           cursor="hand2",
                           command=lambda idx=i: self.show_module(idx))
            btn.pack(fill=tk.X, pady=2)

            # 悬停效果
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORS["nav_hover"]) if b != self.active_button else None)
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLORS["nav_bg"]) if b != self.active_button else None)

            self.nav_buttons.append(btn)

        # 底部分隔和版本信息
        tk.Frame(self.nav_frame, bg="#2d3748", height=1).pack(fill=tk.X, padx=10, pady=10)

        version_lbl = tk.Label(self.nav_frame, text="v1.0.0",
                              font=("Consolas", 9),
                              bg=COLORS["nav_bg"], fg="#718096")
        version_lbl.pack(side=tk.BOTTOM, pady=10)

    def create_content_area(self):
        """创建主内容区域"""
        self.content_frame = tk.Frame(self.main_container, bg=COLORS["bg_main"])
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 模块容器
        self.module_frames = []
        for item in self.nav_items:
            frame = item["module"](self.content_frame)
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            frame.lower()  # 放在底层
            self.module_frames.append(frame)

    def create_status_bar(self):
        """创建底部状态栏"""
        status = tk.Frame(self.main_container, bg="#e2e8f0", height=25)
        status.pack(side=tk.BOTTOM, fill=tk.X)
        status.pack_propagate(False)

        self.status_text = tk.Label(status,
                                   text="就绪 | 欢迎使用智学化学AI辅导系统",
                                   font=("Microsoft YaHei", 9),
                                   bg="#e2e8f0", fg="#4a5568")
        self.status_text.pack(side=tk.LEFT, padx=10)

    def show_module(self, index):
        """显示指定模块"""
        # 隐藏所有模块
        for frame in self.module_frames:
            frame.lower()

        # 显示选中模块
        self.module_frames[index].lift()

        # 更新导航按钮状态
        for i, btn in enumerate(self.nav_buttons):
            if i == index:
                btn.config(bg=COLORS["nav_active"], font=("Microsoft YaHei", 11, "bold"))
            else:
                btn.config(bg=COLORS["nav_bg"], font=("Microsoft YaHei", 11))

        self.active_button = self.nav_buttons[index]

        # 更新状态栏
        module_name = self.nav_items[index]["text"]
        self.status_text.config(text=f"当前模块: {module_name} | 智学化学 v1.0.0")

    def update_time(self):
        """更新时间显示"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=now)
        self.root.after(1000, self.update_time)
