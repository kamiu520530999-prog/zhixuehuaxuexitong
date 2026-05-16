"""
模块2: 化学计算工具箱
功能：摩尔质量计算、溶液浓度换算、化学计量计算、气体摩尔体积计算
"""
import tkinter as tk
from tkinter import ttk, messagebox

from ..utils.chem_parser import parse_formula, calculate_molar_mass, ATOMIC_MASSES


class CalculatorModule(ttk.Frame):
    """化学计算工具箱模块"""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.setup_ui()

    def setup_ui(self):
        """设置界面"""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        # 创建Notebook选项卡
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # 选项卡1: 摩尔质量计算器
        self.molar_mass_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.molar_mass_tab, text="  摩尔质量  ")
        self.setup_molar_mass_tab()

        # 选项卡2: 溶液浓度计算
        self.concentration_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.concentration_tab, text="  溶液浓度  ")
        self.setup_concentration_tab()

        # 选项卡3: 化学计量计算
        self.stoichiometry_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.stoichiometry_tab, text="  化学计量  ")
        self.setup_stoichiometry_tab()

        # 选项卡4: 气体摩尔体积
        self.gas_volume_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.gas_volume_tab, text="  气体摩尔体积  ")
        self.setup_gas_volume_tab()

    # ========== 选项卡1: 摩尔质量计算器 ==========
    def setup_molar_mass_tab(self):
        """摩尔质量计算器界面"""
        self.molar_mass_tab.columnconfigure(0, weight=1)

        # 输入区域
        input_frame = ttk.LabelFrame(self.molar_mass_tab, text="输入化学式", padding=15)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        input_frame.columnconfigure(0, weight=1)

        ttk.Label(input_frame, text="化学式：", font=("Microsoft YaHei", 11)).grid(row=0, column=0, sticky="w")

        input_row = ttk.Frame(input_frame)
        input_row.grid(row=1, column=0, sticky="ew", pady=5)
        input_row.columnconfigure(0, weight=1)

        self.formula_entry = ttk.Entry(input_row, font=("Consolas", 14))
        self.formula_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.formula_entry.insert(0, "H2SO4")
        self.formula_entry.bind("<Return>", lambda e: self.calculate_molar_mass())

        ttk.Button(input_row, text="计算", command=self.calculate_molar_mass).grid(row=0, column=1)
        ttk.Button(input_row, text="清空", command=self.clear_molar_mass).grid(row=0, column=2, padx=(5, 0))

        # 快捷化学式按钮
        quick_frame = ttk.Frame(input_frame)
        quick_frame.grid(row=2, column=0, sticky="w", pady=(5, 0))
        ttk.Label(quick_frame, text="常用化学式：").pack(side=tk.LEFT)
        common_formulas = ["H2O", "CO2", "NaCl", "HCl", "NaOH", "CaCO3", "H2SO4", "Na2CO3", "CuSO4", "Ca(OH)2"]
        for f in common_formulas:
            ttk.Button(quick_frame, text=f, width=8,
                       command=lambda x=f: self.set_formula(x)).pack(side=tk.LEFT, padx=2)

        # 结果显示
        result_frame = ttk.LabelFrame(self.molar_mass_tab, text="计算结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

        scroll = ttk.Scrollbar(result_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.molar_result_text = tk.Text(result_frame, font=("Consolas", 12),
                                         bg="#f5f5f5", wrap=tk.WORD,
                                         yscrollcommand=scroll.set)
        self.molar_result_text.pack(fill=tk.BOTH, expand=True)
        scroll.config(command=self.molar_result_text.yview)

        # 预设显示
        self.calculate_molar_mass()

    def set_formula(self, formula):
        """设置化学式"""
        self.formula_entry.delete(0, tk.END)
        self.formula_entry.insert(0, formula)
        self.calculate_molar_mass()

    def calculate_molar_mass(self):
        """计算摩尔质量"""
        formula = self.formula_entry.get().strip()
        if not formula:
            return

        try:
            total, details = calculate_molar_mass(formula)
            self.molar_result_text.delete("1.0", tk.END)

            if not details:
                self.molar_result_text.insert(tk.END, f"无法解析化学式: {formula}\n")
                return

            self.molar_result_text.insert(tk.END, f"╔══════════════════════════════════════════════════╗\n")
            self.molar_result_text.insert(tk.END, f"║  化学式: {formula:<41}║\n")
            self.molar_result_text.insert(tk.END, f"╠══════════════════════════════════════════════════╣\n")
            self.molar_result_text.insert(tk.END, f"║  {'元素':<8}{'原子数':<10}{'相对原子质量':<14}{'贡献':<12}║\n")
            self.molar_result_text.insert(tk.END, f"╠──────────────────────────────────────────────────╣\n")

            for elem, (count, mass, contribution) in sorted(details.items()):
                self.molar_result_text.insert(tk.END,
                    f"║  {elem:<8}{count:<10}{mass:<14.3f}{contribution:<12.3f}║\n")

            self.molar_result_text.insert(tk.END, f"╠──────────────────────────────────────────────────╣\n")
            self.molar_result_text.insert(tk.END, f"║  {'相对分子质量 Mr =':<45}{total:<4.2f} ║\n")
            self.molar_result_text.insert(tk.END, f"╚══════════════════════════════════════════════════╝\n")

            # 附加信息
            self.molar_result_text.insert(tk.END, f"\n【额外信息】\n")
            total_atoms = sum(d[0] for d in details.values())
            self.molar_result_text.insert(tk.END, f"• 总原子数: {total_atoms}\n")
            self.molar_result_text.insert(tk.END, f"• 元素种类: {len(details)} 种\n")
            self.molar_result_text.insert(tk.END, f"• 1 mol {formula} 的质量为 {total:.2f} g\n")

            # 计算各元素质量分数
            self.molar_result_text.insert(tk.END, f"\n【各元素质量分数】\n")
            for elem, (count, mass, contribution) in sorted(details.items()):
                pct = contribution / total * 100
                bar = "█" * int(pct / 2)
                self.molar_result_text.insert(tk.END, f"  {elem:<4}: {pct:6.2f}% {bar}\n")

        except Exception as e:
            self.molar_result_text.delete("1.0", tk.END)
            self.molar_result_text.insert(tk.END, f"计算错误: {str(e)}\n请检查化学式格式是否正确\n")

    def clear_molar_mass(self):
        """清空摩尔质量计算"""
        self.formula_entry.delete(0, tk.END)
        self.molar_result_text.delete("1.0", tk.END)

    # ========== 选项卡2: 溶液浓度计算 ==========
    def setup_concentration_tab(self):
        """溶液浓度计算界面"""
        self.concentration_tab.columnconfigure(0, weight=1)
        self.concentration_tab.columnconfigure(1, weight=1)

        # 左侧: 质量分数 → 物质的量浓度
        left_frame = ttk.LabelFrame(self.concentration_tab, text="质量分数 → 物质的量浓度", padding=10)
        left_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        ttk.Label(left_frame, text="溶质质量分数 ω (%)：").grid(row=0, column=0, sticky="w", pady=2)
        self.w_to_c_omega = ttk.Entry(left_frame, width=15, font=("Consolas", 11))
        self.w_to_c_omega.grid(row=0, column=1, pady=2)
        self.w_to_c_omega.insert(0, "98")

        ttk.Label(left_frame, text="溶液密度 ρ (g/cm³)：").grid(row=1, column=0, sticky="w", pady=2)
        self.w_to_c_rho = ttk.Entry(left_frame, width=15, font=("Consolas", 11))
        self.w_to_c_rho.grid(row=1, column=1, pady=2)
        self.w_to_c_rho.insert(0, "1.84")

        ttk.Label(left_frame, text="溶质摩尔质量 M (g/mol)：").grid(row=2, column=0, sticky="w", pady=2)
        self.w_to_c_M = ttk.Entry(left_frame, width=15, font=("Consolas", 11))
        self.w_to_c_M.grid(row=2, column=1, pady=2)
        self.w_to_c_M.insert(0, "98")

        ttk.Button(left_frame, text="计算物质的量浓度", command=self.w_to_c_calculate).grid(row=3, column=0, columnspan=2, pady=10)

        self.w_to_c_result = ttk.Label(left_frame, text="结果将显示在这里", font=("Consolas", 12), foreground="#2e7d32")
        self.w_to_c_result.grid(row=4, column=0, columnspan=2, pady=5)

        ttk.Label(left_frame, text="公式: c = 1000 × ρ × ω / M",
                  font=("Consolas", 9), foreground="#666").grid(row=5, column=0, columnspan=2, pady=(10, 0))

        # 右侧: 物质的量浓度 → 质量分数
        right_frame = ttk.LabelFrame(self.concentration_tab, text="物质的量浓度 → 质量分数", padding=10)
        right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        ttk.Label(right_frame, text="物质的量浓度 c (mol/L)：").grid(row=0, column=0, sticky="w", pady=2)
        self.c_to_w_c = ttk.Entry(right_frame, width=15, font=("Consolas", 11))
        self.c_to_w_c.grid(row=0, column=1, pady=2)
        self.c_to_w_c.insert(0, "18.4")

        ttk.Label(right_frame, text="溶液密度 ρ (g/cm³)：").grid(row=1, column=0, sticky="w", pady=2)
        self.c_to_w_rho = ttk.Entry(right_frame, width=15, font=("Consolas", 11))
        self.c_to_w_rho.grid(row=1, column=1, pady=2)
        self.c_to_w_rho.insert(0, "1.84")

        ttk.Label(right_frame, text="溶质摩尔质量 M (g/mol)：").grid(row=2, column=0, sticky="w", pady=2)
        self.c_to_w_M = ttk.Entry(right_frame, width=15, font=("Consolas", 11))
        self.c_to_w_M.grid(row=2, column=1, pady=2)
        self.c_to_w_M.insert(0, "98")

        ttk.Button(right_frame, text="计算质量分数", command=self.c_to_w_calculate).grid(row=3, column=0, columnspan=2, pady=10)

        self.c_to_w_result = ttk.Label(right_frame, text="结果将显示在这里", font=("Consolas", 12), foreground="#2e7d32")
        self.c_to_w_result.grid(row=4, column=0, columnspan=2, pady=5)

        ttk.Label(right_frame, text="公式: ω = c × M / (1000 × ρ)",
                  font=("Consolas", 9), foreground="#666").grid(row=5, column=0, columnspan=2, pady=(10, 0))

        # 稀释计算
        dilute_frame = ttk.LabelFrame(self.concentration_tab, text="溶液稀释计算", padding=10)
        dilute_frame.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        ttk.Label(dilute_frame, text="浓溶液浓度 C1：").grid(row=0, column=0, sticky="w")
        self.c1_entry = ttk.Entry(dilute_frame, width=10, font=("Consolas", 11))
        self.c1_entry.grid(row=0, column=1, padx=5)
        self.c1_entry.insert(0, "18.4")

        ttk.Label(dilute_frame, text="体积 V1：").grid(row=0, column=2, sticky="w", padx=(15, 0))
        self.v1_entry = ttk.Entry(dilute_frame, width=10, font=("Consolas", 11))
        self.v1_entry.grid(row=0, column=3, padx=5)
        self.v1_entry.insert(0, "10")

        ttk.Label(dilute_frame, text="稀溶液浓度 C2：").grid(row=0, column=4, sticky="w", padx=(15, 0))
        self.c2_entry = ttk.Entry(dilute_frame, width=10, font=("Consolas", 11))
        self.c2_entry.grid(row=0, column=5, padx=5)
        self.c2_entry.insert(0, "0.5")

        ttk.Label(dilute_frame, text="体积 V2 = ?").grid(row=0, column=6, sticky="w", padx=(15, 0))
        self.v2_result = ttk.Label(dilute_frame, text="", font=("Consolas", 11, "bold"), foreground="#1565c0")
        self.v2_result.grid(row=0, column=7, padx=5)

        ttk.Button(dilute_frame, text="计算 V2", command=self.dilute_calculate).grid(row=1, column=0, columnspan=8, pady=10)

        ttk.Label(dilute_frame, text="公式: C1 × V1 = C2 × V2（稀释前后溶质物质的量不变）",
                  font=("Consolas", 9), foreground="#666").grid(row=2, column=0, columnspan=8)

    def w_to_c_calculate(self):
        """质量分数 → 物质的量浓度"""
        try:
            omega = float(self.w_to_c_omega.get()) / 100  # 转为小数
            rho = float(self.w_to_c_rho.get())
            M = float(self.w_to_c_M.get())
            c = 1000 * rho * omega / M
            self.w_to_c_result.config(text=f"物质的量浓度 c = {c:.2f} mol/L")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def c_to_w_calculate(self):
        """物质的量浓度 → 质量分数"""
        try:
            c = float(self.c_to_w_c.get())
            rho = float(self.c_to_w_rho.get())
            M = float(self.c_to_w_M.get())
            omega = c * M / (1000 * rho) * 100
            self.c_to_w_result.config(text=f"质量分数 ω = {omega:.2f}%")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def dilute_calculate(self):
        """稀释计算"""
        try:
            c1 = float(self.c1_entry.get())
            v1 = float(self.v1_entry.get())
            c2 = float(self.c2_entry.get())
            if c2 == 0:
                messagebox.showerror("错误", "C2不能为0")
                return
            v2 = c1 * v1 / c2
            self.v2_result.config(text=f"{v2:.2f} mL")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    # ========== 选项卡3: 化学计量计算 ==========
    def setup_stoichiometry_tab(self):
        """化学计量计算界面"""
        self.stoichiometry_tab.columnconfigure(0, weight=1)

        # 方程式输入
        eq_frame = ttk.LabelFrame(self.stoichiometry_tab, text="化学方程式", padding=10)
        eq_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(eq_frame, text="已配平的方程式（格式: aA + bB → cC + dD）：").pack(anchor="w")
        self.stoich_eq = ttk.Entry(eq_frame, font=("Consolas", 13))
        self.stoich_eq.pack(fill=tk.X, pady=5)
        self.stoich_eq.insert(0, "2H2 + O2 → 2H2O")

        # 已知物质
        known_frame = ttk.LabelFrame(self.stoichiometry_tab, text="已知物质", padding=10)
        known_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(known_frame, text="已知物质的化学式：").grid(row=0, column=0, sticky="w")
        self.known_formula = ttk.Entry(known_frame, width=15, font=("Consolas", 11))
        self.known_formula.grid(row=0, column=1, padx=5)
        self.known_formula.insert(0, "H2")

        ttk.Label(known_frame, text="已知质量 (g)：").grid(row=0, column=2, sticky="w", padx=(20, 0))
        self.known_mass = ttk.Entry(known_frame, width=12, font=("Consolas", 11))
        self.known_mass.grid(row=0, column=3, padx=5)
        self.known_mass.insert(0, "4")

        # 求解物质
        solve_frame = ttk.LabelFrame(self.stoichiometry_tab, text="求解物质", padding=10)
        solve_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(solve_frame, text="要求物质的化学式：").grid(row=0, column=0, sticky="w")
        self.target_formula = ttk.Entry(solve_frame, width=15, font=("Consolas", 11))
        self.target_formula.grid(row=0, column=1, padx=5)
        self.target_formula.insert(0, "H2O")

        ttk.Button(solve_frame, text="计算", command=self.stoich_calculate).grid(row=0, column=2, padx=20)

        # 结果
        self.stoich_result = ttk.Label(self.stoichiometry_tab, text="结果将显示在这里",
                                       font=("Consolas", 14), foreground="#1565c0",
                                       wraplength=700)
        self.stoich_result.pack(pady=20)

        # 步骤显示
        step_scroll = ttk.Scrollbar(self.stoichiometry_tab)
        step_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.stoich_steps = tk.Text(self.stoichiometry_tab, height=10, font=("Microsoft YaHei", 10),
                                     wrap=tk.WORD, yscrollcommand=step_scroll.set)
        self.stoich_steps.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        step_scroll.config(command=self.stoich_steps.yview)

        # 公式说明
        ttk.Label(self.stoichiometry_tab,
                  text="计算公式: m(目标) = m(已知) / M(已知) × (目标系数/已知系数) × M(目标)",
                  font=("Consolas", 9), foreground="#666").pack(pady=5)

    def stoich_calculate(self):
        """化学计量计算"""
        try:
            eq = self.stoich_eq.get().strip()
            known_f = self.known_formula.get().strip()
            known_m = float(self.known_mass.get())
            target_f = self.target_formula.get().strip()

            if not all([eq, known_f, target_f]):
                messagebox.showwarning("提示", "请填写完整信息")
                return

            # 解析方程式 - 找到各物质的系数
            # 简单解析：按+分割，提取系数和化学式
            known_coef = 1
            target_coef = 1

            # 解析方程式
            eq = eq.replace(" ", "")
            for arrow in ['→', '->', '=', '<=>', '⇌']:
                if arrow in eq:
                    left, right = eq.split(arrow, 1)
                    break
            else:
                messagebox.showerror("错误", "方程式格式不正确，请使用→分隔")
                return

            all_items = []
            for side in [left, right]:
                for item in side.split('+'):
                    item = item.strip()
                    if not item:
                        continue
                    coef_str = ''
                    formula_str = ''
                    for ch in item:
                        if ch.isdigit() and not formula_str:
                            coef_str += ch
                        else:
                            formula_str += ch
                    coef = int(coef_str) if coef_str else 1
                    all_items.append((coef, formula_str))

            # 找到已知物质和目标物质的系数
            found_known = False
            found_target = False
            for coef, formula in all_items:
                if formula == known_f:
                    known_coef = coef
                    found_known = True
                if formula == target_f:
                    target_coef = coef
                    found_target = True

            if not found_known:
                messagebox.showerror("错误", f"方程式中未找到物质: {known_f}")
                return
            if not found_target:
                messagebox.showerror("错误", f"方程式中未找到物质: {target_f}")
                return

            # 计算摩尔质量
            known_M, _ = calculate_molar_mass(known_f)
            target_M, _ = calculate_molar_mass(target_f)

            # 计算
            known_moles = known_m / known_M
            target_moles = known_moles * (target_coef / known_coef)
            target_mass = target_moles * target_M

            # 显示结果
            self.stoich_result.config(text=f"{target_f} 的质量 = {target_mass:.2f} g")

            # 显示步骤
            self.stoich_steps.delete("1.0", tk.END)
            steps = []
            steps.append(f"步骤1: 确定方程式中各物质的化学计量数")
            steps.append(f"  {known_f} 的系数 = {known_coef}")
            steps.append(f"  {target_f} 的系数 = {target_coef}")
            steps.append("")
            steps.append(f"步骤2: 计算各物质的摩尔质量")
            steps.append(f"  M({known_f}) = {known_M:.2f} g/mol")
            steps.append(f"  M({target_f}) = {target_M:.2f} g/mol")
            steps.append("")
            steps.append(f"步骤3: 计算已知物质的物质的量")
            steps.append(f"  n({known_f}) = m / M = {known_m:.2f} g / {known_M:.2f} g/mol = {known_moles:.4f} mol")
            steps.append("")
            steps.append(f"步骤4: 根据化学计量数之比计算目标物质的物质的量")
            steps.append(f"  n({target_f}) / {target_coef} = n({known_f}) / {known_coef}")
            steps.append(f"  n({target_f}) = {known_moles:.4f} × ({target_coef}/{known_coef}) = {target_moles:.4f} mol")
            steps.append("")
            steps.append(f"步骤5: 计算目标物质的质量")
            steps.append(f"  m({target_f}) = n × M = {target_moles:.4f} mol × {target_M:.2f} g/mol = {target_mass:.2f} g")

            self.stoich_steps.insert(tk.END, "\n".join(steps))

        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
        except Exception as e:
            messagebox.showerror("错误", f"计算失败: {str(e)}")

    # ========== 选项卡4: 气体摩尔体积 ==========
    def setup_gas_volume_tab(self):
        """气体摩尔体积计算界面"""
        self.gas_volume_tab.columnconfigure(0, weight=1)

        # STP说明
        info_frame = ttk.LabelFrame(self.gas_volume_tab, text="标准状况 (STP/STPD)", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        info_text = """
• 标准状况定义: 0°C (273.15 K), 101.325 kPa (1 标准大气压)
• 气体摩尔体积 Vm = 22.4 L/mol
• 1 mol 任何气体在标准状况下体积约为 22.4 L
• 公式: V = n × Vm = (m / M) × 22.4
• 公式: n = V / 22.4
        """
        ttk.Label(info_frame, text=info_text, font=("Microsoft YaHei", 10), justify=tk.LEFT).pack(anchor="w")

        # 计算区域
        calc_frame = ttk.LabelFrame(self.gas_volume_tab, text="气体体积计算", padding=10)
        calc_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(calc_frame, text="气体化学式：").grid(row=0, column=0, sticky="w")
        self.gas_formula = ttk.Entry(calc_frame, width=15, font=("Consolas", 11))
        self.gas_formula.grid(row=0, column=1, padx=5)
        self.gas_formula.insert(0, "O2")

        ttk.Label(calc_frame, text="气体质量 (g)：").grid(row=1, column=0, sticky="w", pady=2)
        self.gas_mass = ttk.Entry(calc_frame, width=15, font=("Consolas", 11))
        self.gas_mass.grid(row=1, column=1, padx=5, pady=2)
        self.gas_mass.insert(0, "32")

        ttk.Button(calc_frame, text="计算 STP 下体积", command=self.gas_vol_calculate).grid(row=2, column=0, columnspan=2, pady=10)

        self.gas_vol_result = ttk.Label(calc_frame, text="", font=("Consolas", 14, "bold"), foreground="#1565c0")
        self.gas_vol_result.grid(row=3, column=0, columnspan=2)

        # 反向计算
        rev_frame = ttk.LabelFrame(self.gas_volume_tab, text="已知体积求物质的量/质量", padding=10)
        rev_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(rev_frame, text="气体体积 V (L)：").grid(row=0, column=0, sticky="w")
        self.gas_V = ttk.Entry(rev_frame, width=15, font=("Consolas", 11))
        self.gas_V.grid(row=0, column=1, padx=5)
        self.gas_V.insert(0, "22.4")

        ttk.Label(rev_frame, text="气体化学式：").grid(row=1, column=0, sticky="w", pady=2)
        self.gas_formula2 = ttk.Entry(rev_frame, width=15, font=("Consolas", 11))
        self.gas_formula2.grid(row=1, column=1, padx=5, pady=2)
        self.gas_formula2.insert(0, "H2")

        ttk.Button(rev_frame, text="计算物质的量和质量", command=self.gas_reverse_calculate).grid(row=2, column=0, columnspan=2, pady=10)

        self.gas_rev_result = ttk.Label(rev_frame, text="", font=("Consolas", 12), foreground="#2e7d32")
        self.gas_rev_result.grid(row=3, column=0, columnspan=2)

        # 常用气体参考
        ref_frame = ttk.LabelFrame(self.gas_volume_tab, text="常见气体 STP 下 1 mol 的体积", padding=10)
        ref_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        ref_text = """
气体        化学式     M(g/mol)    V(STP) = 22.4 L
────────────────────────────────────
氢气        H₂         2.016       22.4 L
氮气        N₂         28.02       22.4 L
氧气        O₂         32.00       22.4 L
氯气        Cl₂        70.90       22.4 L
二氧化碳    CO₂        44.01       22.4 L
一氧化碳    CO         28.01       22.4 L
氨气        NH₃        17.03       22.4 L
氯化氢      HCl        36.46       22.4 L
甲烷        CH₄        16.04       22.4 L
二氧化硫    SO₂        64.06       22.4 L

注意: 标准状况下，水(H₂O)是液体不是气体！
        """
        scroll = ttk.Scrollbar(ref_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        ref_widget = tk.Text(ref_frame, font=("Consolas", 10), height=15, wrap=tk.WORD,
                              yscrollcommand=scroll.set)
        ref_widget.pack(fill=tk.BOTH, expand=True)
        ref_widget.insert(tk.END, ref_text)
        ref_widget.config(state=tk.DISABLED)
        scroll.config(command=ref_widget.yview)

    def gas_vol_calculate(self):
        """计算气体体积"""
        try:
            formula = self.gas_formula.get().strip()
            mass = float(self.gas_mass.get())

            M, _ = calculate_molar_mass(formula)
            n = mass / M
            V = n * 22.4

            self.gas_vol_result.config(
                text=f"n({formula}) = {mass:.2f} g / {M:.2f} g/mol = {n:.4f} mol\n"
                     f"V = {n:.4f} mol × 22.4 L/mol = {V:.2f} L (STP)")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def gas_reverse_calculate(self):
        """反向计算"""
        try:
            V = float(self.gas_V.get())
            formula = self.gas_formula2.get().strip()

            n = V / 22.4
            M, _ = calculate_molar_mass(formula)
            m = n * M

            self.gas_rev_result.config(
                text=f"n({formula}) = {V:.2f} L / 22.4 L/mol = {n:.4f} mol\n"
                     f"m({formula}) = {n:.4f} mol × {M:.2f} g/mol = {m:.2f} g")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
