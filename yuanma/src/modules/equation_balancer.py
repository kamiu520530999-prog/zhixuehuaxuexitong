"""
模块1: 化学方程式配平器
功能：自动配平方程式、配平步骤解析、练习模式（50+题库）
"""
import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
import os
import sys

# 导入工具模块
from ..utils.chem_parser import parse_formula, validate_formula, split_reactants_products, extract_coefficient
from ..utils.balancer_engine import balance_equation, format_balanced_equation, get_balance_steps_description


def get_data_path(filename):
    """获取数据文件路径（支持打包后路径）"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, 'data', filename)
    return os.path.join(os.path.dirname(__file__), '..', 'data', filename)


class EquationBalancerModule(ttk.Frame):
    """化学方程式配平器模块"""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.equations_db = []
        self.current_practice = None  # 当前练习题目
        self.load_equations()
        self.setup_ui()

    def load_equations(self):
        """加载方程式题库"""
        try:
            with open(get_data_path('equations.json'), 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.equations_db = data.get('equations', [])
        except Exception as e:
            self.equations_db = []
            print(f"加载方程式题库失败: {e}")

    def setup_ui(self):
        """设置界面"""
        # 主容器
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ===== 上半部分：自动配平 =====
        auto_frame = ttk.LabelFrame(self, text="🧪 化学方程式自动配平", padding=10)
        auto_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        auto_frame.columnconfigure(1, weight=1)

        # 输入区域
        ttk.Label(auto_frame, text="输入方程式：").grid(row=0, column=0, sticky="w")

        input_frame = ttk.Frame(auto_frame)
        input_frame.grid(row=1, column=0, columnspan=3, pady=5, sticky="ew")
        input_frame.columnconfigure(0, weight=1)

        self.equation_input = ttk.Entry(input_frame, font=("Consolas", 14))
        self.equation_input.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.equation_input.insert(0, "H2 + O2 → H2O")

        # 快捷箭头按钮
        arrow_btn_frame = ttk.Frame(input_frame)
        arrow_btn_frame.grid(row=0, column=1)
        ttk.Button(arrow_btn_frame, text="→", width=3,
                   command=lambda: self.insert_arrow("→")).pack(side=tk.LEFT, padx=2)
        ttk.Button(arrow_btn_frame, text="+", width=3,
                   command=lambda: self.insert_text("+")).pack(side=tk.LEFT, padx=2)

        # 按钮行
        btn_frame = ttk.Frame(auto_frame)
        btn_frame.grid(row=2, column=0, columnspan=3, pady=5)

        ttk.Button(btn_frame, text="🔍 配平方程式", command=self.balance_equation_action).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🎲 随机例题", command=self.load_random_example).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ 清空", command=self.clear_auto).pack(side=tk.LEFT, padx=5)

        # 结果显示区域
        result_frame = ttk.Frame(auto_frame)
        result_frame.grid(row=3, column=0, columnspan=3, pady=5, sticky="ew")
        result_frame.columnconfigure(0, weight=1)

        ttk.Label(result_frame, text="配平结果：", font=("Microsoft YaHei", 10, "bold")).grid(row=0, column=0, sticky="w")

        self.result_text = tk.Text(result_frame, height=4, font=("Consolas", 13),
                                   bg="#e8f5e9", fg="#1b5e20", wrap=tk.WORD)
        self.result_text.grid(row=1, column=0, sticky="ew", pady=2)
        self.result_text.config(state=tk.DISABLED)

        ttk.Label(result_frame, text="配平步骤：", font=("Microsoft YaHei", 10, "bold")).grid(row=2, column=0, sticky="w", pady=(5, 0))

        # 步骤显示（滚动文本框）
        step_scroll = ttk.Scrollbar(result_frame)
        step_scroll.grid(row=3, column=1, sticky="ns")
        self.step_text = tk.Text(result_frame, height=6, font=("Microsoft YaHei", 10),
                                 bg="#fafafa", fg="#333", wrap=tk.WORD,
                                 yscrollcommand=step_scroll.set)
        self.step_text.grid(row=3, column=0, sticky="ew", pady=2)
        step_scroll.config(command=self.step_text.yview)

        # ===== 下半部分：练习模式 =====
        practice_frame = ttk.LabelFrame(self, text="✏️ 练习模式", padding=10)
        practice_frame.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="nsew")
        practice_frame.columnconfigure(0, weight=1)
        practice_frame.rowconfigure(3, weight=1)

        # 练习控制栏
        ctrl_frame = ttk.Frame(practice_frame)
        ctrl_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))

        ttk.Button(ctrl_frame, text="🎲 随机出题", command=self.generate_practice).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctrl_frame, text="📋 按类型出题", command=self.show_category_dialog).pack(side=tk.LEFT, padx=5)

        self.category_label = ttk.Label(ctrl_frame, text="", font=("Microsoft YaHei", 9), foreground="#666")
        self.category_label.pack(side=tk.LEFT, padx=20)

        # 题目显示
        ttk.Label(practice_frame, text="请配平方程式：", font=("Microsoft YaHei", 10, "bold")).grid(row=1, column=0, sticky="w")

        self.question_label = ttk.Label(practice_frame, text="点击下方按钮开始练习...",
                                        font=("Consolas", 16), foreground="#1a365d",
                                        wraplength=700, justify=tk.CENTER)
        self.question_label.grid(row=2, column=0, pady=10)

        # 答题区域
        answer_frame = ttk.Frame(practice_frame)
        answer_frame.grid(row=3, column=0, sticky="ew", pady=5)
        answer_frame.columnconfigure(0, weight=1)

        ttk.Label(answer_frame, text="你的答案：").grid(row=0, column=0, sticky="w")
        self.answer_input = ttk.Entry(answer_frame, font=("Consolas", 14))
        self.answer_input.grid(row=1, column=0, sticky="ew", pady=2)
        self.answer_input.bind("<Return>", lambda e: self.check_answer())

        ttk.Button(answer_frame, text="✅ 提交答案", command=self.check_answer).grid(row=1, column=1, padx=5)

        # 反馈区域
        self.feedback_label = ttk.Label(answer_frame, text="", font=("Microsoft YaHei", 11),
                                        wraplength=700)
        self.feedback_label.grid(row=2, column=0, columnspan=2, pady=5)

        # 历史记录
        history_frame = ttk.LabelFrame(practice_frame, text="练习记录", padding=5)
        history_frame.grid(row=4, column=0, sticky="ew", pady=5)

        hist_scroll = ttk.Scrollbar(history_frame)
        hist_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_text = tk.Text(history_frame, height=4, font=("Microsoft YaHei", 9),
                                    wrap=tk.WORD, yscrollcommand=hist_scroll.set)
        self.history_text.pack(fill=tk.BOTH, expand=True)
        hist_scroll.config(command=self.history_text.yview)
        self.history_text.config(state=tk.DISABLED)

    def insert_arrow(self, arrow):
        """插入箭头符号"""
        self.equation_input.insert(tk.INSERT, f" {arrow} ")
        self.equation_input.focus()

    def insert_text(self, text):
        """插入文本"""
        self.equation_input.insert(tk.INSERT, f" {text} ")
        self.equation_input.focus()

    def clear_auto(self):
        """清空自动配平区域"""
        self.equation_input.delete(0, tk.END)
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state=tk.DISABLED)
        self.step_text.delete("1.0", tk.END)

    def balance_equation_action(self):
        """执行配平操作"""
        eq_str = self.equation_input.get().strip()
        if not eq_str:
            messagebox.showwarning("提示", "请输入化学方程式")
            return

        # 解析方程式
        reactants, products = split_reactants_products(eq_str)
        if not reactants or not products:
            messagebox.showerror("错误", "方程式格式不正确\n请使用箭头分隔反应物和生成物\n例如: H2 + O2 → H2O")
            return

        # 配平
        success, coefficients, steps = balance_equation(reactants, products)

        if success:
            balanced_eq = format_balanced_equation(reactants, products, coefficients)

            # 显示结果
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, balanced_eq)
            self.result_text.config(state=tk.DISABLED)

            # 显示步骤
            detailed_steps = get_balance_steps_description(reactants, products, coefficients)
            self.step_text.delete("1.0", tk.END)
            self.step_text.insert(tk.END, detailed_steps + "\n\n" + steps)
        else:
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete("1.0", tk.END)
            self.result_text.insert(tk.END, f"配平失败: {steps}")
            self.result_text.config(state=tk.DISABLED)

    def load_random_example(self):
        """加载随机例题"""
        if not self.equations_db:
            messagebox.showwarning("提示", "题库为空")
            return
        eq = random.choice(self.equations_db)
        self.equation_input.delete(0, tk.END)
        self.equation_input.insert(0, eq['unbalanced'])
        self.balance_equation_action()

    def generate_practice(self):
        """生成随机练习题"""
        if not self.equations_db:
            messagebox.showwarning("提示", "题库为空，无法出题")
            return

        self.current_practice = random.choice(self.equations_db)
        self.question_label.config(text=self.current_practice['unbalanced'])
        self.category_label.config(text=f"类型: {self.current_practice['type']} | 类别: {self.current_practice['category']}")
        self.answer_input.delete(0, tk.END)
        self.feedback_label.config(text="", foreground="#333")

    def show_category_dialog(self):
        """按类型出题对话框"""
        if not self.equations_db:
            return

        categories = sorted(set(eq['category'] for eq in self.equations_db))
        types = sorted(set(eq['type'] for eq in self.equations_db))

        dialog = tk.Toplevel(self)
        dialog.title("选择题目类型")
        dialog.geometry("300x200")
        dialog.transient(self)
        dialog.grab_set()

        ttk.Label(dialog, text="按反应类型：", font=("Microsoft YaHei", 10, "bold")).pack(pady=(10, 2))
        type_var = tk.StringVar()
        type_combo = ttk.Combobox(dialog, textvariable=type_var, values=types, state="readonly", width=25)
        type_combo.pack()

        ttk.Label(dialog, text="按知识类别：", font=("Microsoft YaHei", 10, "bold")).pack(pady=(10, 2))
        cat_var = tk.StringVar()
        cat_combo = ttk.Combobox(dialog, textvariable=cat_var, values=categories, state="readonly", width=25)
        cat_combo.pack()

        def do_filter():
            t = type_var.get()
            c = cat_var.get()
            filtered = self.equations_db[:]
            if t:
                filtered = [eq for eq in filtered if eq['type'] == t]
            if c:
                filtered = [eq for eq in filtered if eq['category'] == c]
            if filtered:
                self.current_practice = random.choice(filtered)
                self.question_label.config(text=self.current_practice['unbalanced'])
                label_text = ""
                if t:
                    label_text += f"类型: {t}"
                if c:
                    label_text += f" | 类别: {c}" if label_text else f"类别: {c}"
                self.category_label.config(text=label_text)
                self.answer_input.delete(0, tk.END)
                self.feedback_label.config(text="", foreground="#333")
                dialog.destroy()
            else:
                messagebox.showwarning("提示", "该条件下没有题目", parent=dialog)

        ttk.Button(dialog, text="出题", command=do_filter).pack(pady=15)

    def check_answer(self):
        """检查答案"""
        if not self.current_practice:
            messagebox.showwarning("提示", "请先点击「随机出题」或「按类型出题」按钮生成题目")
            return

        user_answer = self.answer_input.get().strip()
        if not user_answer:
            messagebox.showwarning("提示", "请输入你的答案")
            return

        correct_answer = self.current_practice['balanced']

        # 标准化答案进行比较
        normalized_user = self.normalize_equation(user_answer)
        normalized_correct = self.normalize_equation(correct_answer)

        if normalized_user == normalized_correct:
            self.feedback_label.config(text=f"✅ 回答正确！\n{correct_answer}\n{self.current_practice.get('description', '')}",
                                      foreground="#2e7d32")
            self.add_history(f"✅ {self.current_practice['unbalanced']} → 正确")
        else:
            self.feedback_label.config(
                text=f"❌ 回答错误\n正确答案是: {correct_answer}\n{self.current_practice.get('description', '')}",
                foreground="#c62828")
            self.add_history(f"❌ {self.current_practice['unbalanced']} → 错误 (你的: {user_answer})")

    def normalize_equation(self, eq_str):
        """
        标准化方程式用于比较
        1. 统一箭头
        2. 去除空格
        3. 排序各边的物质
        """
        # 统一箭头
        for arrow in ['→', '<-', '->', '=', '<=>', '⇌']:
            if arrow in eq_str:
                parts = eq_str.split(arrow)
                if len(parts) == 2:
                    left = parts[0].strip()
                    right = parts[1].strip()
                    # 分割各物质
                    left_items = sorted([x.strip() for x in left.split('+')])
                    right_items = sorted([x.strip() for x in right.split('+')])
                    return ('+'.join(left_items), '+'.join(right_items))
        return eq_str.replace(" ", "")

    def add_history(self, text):
        """添加到历史记录"""
        self.history_text.config(state=tk.NORMAL)
        self.history_text.insert(tk.END, text + "\n")
        self.history_text.see(tk.END)
        self.history_text.config(state=tk.DISABLED)
