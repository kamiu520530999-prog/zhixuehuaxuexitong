"""
化学式解析器 - 解析化学式，计算摩尔质量等
"""
import re
from collections import Counter


# 相对原子质量表（IUPAC 2023标准值）
ATOMIC_MASSES = {
    'H': 1.008, 'He': 4.003, 'Li': 6.941, 'Be': 9.012, 'B': 10.81,
    'C': 12.01, 'N': 14.01, 'O': 16.00, 'F': 19.00, 'Ne': 20.18,
    'Na': 22.99, 'Mg': 24.31, 'Al': 26.98, 'Si': 28.09, 'P': 30.97,
    'S': 32.06, 'Cl': 35.45, 'K': 39.10, 'Ar': 39.95, 'Ca': 40.08,
    'Sc': 44.96, 'Ti': 47.87, 'V': 50.94, 'Cr': 52.00, 'Mn': 54.94,
    'Fe': 55.85, 'Co': 58.93, 'Ni': 58.69, 'Cu': 63.55, 'Zn': 65.38,
    'Ga': 69.72, 'Ge': 72.63, 'As': 74.92, 'Se': 78.96, 'Br': 79.90,
    'Kr': 83.80, 'Rb': 85.47, 'Sr': 87.62, 'Y': 88.91, 'Zr': 91.22,
    'Nb': 92.91, 'Mo': 95.96, 'Tc': 98, 'Ru': 101.1, 'Rh': 102.9,
    'Pd': 106.4, 'Ag': 107.9, 'Cd': 112.4, 'In': 114.8, 'Sn': 118.7,
    'Sb': 121.8, 'Te': 127.6, 'I': 126.9, 'Xe': 131.3, 'Cs': 132.9,
    'Ba': 137.3, 'La': 138.9, 'Ce': 140.1, 'Pr': 140.9, 'Nd': 144.2,
    'Pm': 145, 'Sm': 150.4, 'Eu': 152.0, 'Gd': 157.3, 'Tb': 158.9,
    'Dy': 162.5, 'Ho': 164.9, 'Er': 167.3, 'Tm': 168.9, 'Yb': 173.0,
    'Lu': 175.0, 'Hf': 178.5, 'Ta': 180.9, 'W': 183.8, 'Re': 186.2,
    'Os': 190.2, 'Ir': 192.2, 'Pt': 195.1, 'Au': 197.0, 'Hg': 200.6,
    'Tl': 204.4, 'Pb': 207.2, 'Bi': 209.0, 'Po': 209, 'At': 210,
    'Rn': 222, 'Fr': 223, 'Ra': 226, 'Ac': 227, 'Th': 232.0,
    'Pa': 231.0, 'U': 238.0, 'Np': 237, 'Pu': 244, 'Am': 243,
    'Cm': 247, 'Bk': 247, 'Cf': 251, 'Es': 252, 'Fm': 257,
    'Md': 258, 'No': 259, 'Lr': 262, 'Rf': 267, 'Db': 270,
    'Sg': 271, 'Bh': 270, 'Hs': 277, 'Mt': 276, 'Ds': 281,
    'Rg': 280, 'Cn': 285, 'Nh': 284, 'Fl': 289, 'Mc': 288,
    'Lv': 293, 'Ts': 294, 'Og': 294,
}


def parse_formula(formula):
    """
    解析化学式，返回元素计数字典
    支持：H2SO4, Ca(OH)2, Al2(SO4)3, CuSO4·5H2O, 5H2O 等格式
    """
    if not formula or not formula.strip():
        return {}

    formula = formula.strip()
    # 处理结晶水（如 CuSO4·5H2O）
    if '\u00b7' in formula:  # 中间点
        parts = formula.split('\u00b7')
        total = Counter()
        for part in parts:
            counts = parse_formula(part)
            total.update(counts)
        return dict(total)
    if '.' in formula and not formula.startswith('.'):
        # 简单处理点号分隔（避免与元素符号冲突）
        parts = formula.split('.')
        total = Counter()
        for part in parts:
            counts = parse_formula(part)
            total.update(counts)
        return dict(total)

    # 处理前导系数（如 "5H2O"）
    leading_coef = 1
    i = 0
    n = len(formula)
    coef_str = ''
    while i < n and formula[i].isdigit():
        coef_str += formula[i]
        i += 1
    if coef_str and i < n:
        # 有前导数字且后面有内容，视为系数
        leading_coef = int(coef_str)
        formula = formula[i:]
        n = len(formula)

    def parse_group(start):
        """解析一组字符（可能包含括号），返回元素计数和结束位置"""
        local_counts = Counter()
        i = start
        nlocal = len(formula)
        while i < nlocal:
            ch = formula[i]
            if ch == '(' or ch == '[' or ch == '{':
                # 找到匹配的闭合括号
                close = {'(': ')', '[': ']', '{': '}'}.get(ch)
                # 找到对应的闭合括号（考虑嵌套）
                depth = 1
                j = i + 1
                while j < nlocal and depth > 0:
                    if formula[j] == ch:
                        depth += 1
                    elif formula[j] == close:
                        depth -= 1
                    j += 1
                # 解析括号内的内容
                inner_counts = Counter()
                inner = formula[i+1:j-1]
                inner_result = parse_formula(inner)
                inner_counts.update(inner_result)
                # 检查括号后的系数
                i = j
                coef_str = ''
                while i < nlocal and formula[i].isdigit():
                    coef_str += formula[i]
                    i += 1
                coef = int(coef_str) if coef_str else 1
                for elem, cnt in inner_counts.items():
                    local_counts[elem] += cnt * coef
            elif ch == ')' or ch == ']' or ch == '}':
                # 不应在此遇到闭合括号
                i += 1
            elif ch.isupper():
                # 元素符号：大写字母开头
                elem = ch
                i += 1
                if i < nlocal and formula[i].islower():
                    elem += formula[i]
                    i += 1
                # 读取下标数字
                num_str = ''
                while i < nlocal and formula[i].isdigit():
                    num_str += formula[i]
                    i += 1
                num = int(num_str) if num_str else 1
                local_counts[elem] += num
            else:
                i += 1
        return local_counts, i

    result, _ = parse_group(0)
    # 应用前导系数
    if leading_coef > 1:
        for elem in result:
            result[elem] *= leading_coef
    return dict(result)


def calculate_molar_mass(formula):
    """
    计算化学式的相对分子质量
    返回：(总质量, {元素: (个数, 贡献质量)})
    """
    counts = parse_formula(formula)
    if not counts:
        return 0.0, {}

    total = 0.0
    details = {}
    for elem, count in sorted(counts.items()):
        mass = ATOMIC_MASSES.get(elem, 0)
        contribution = mass * count
        total += contribution
        details[elem] = (count, mass, contribution)

    return round(total, 2), details


def format_element_breakdown(formula):
    """
    格式化显示元素组成分析
    """
    total, details = calculate_molar_mass(formula)
    if not details:
        return "无法解析化学式"

    lines = [f"化学式: {formula}"]
    lines.append(f"{'元素':<6} {'个数':<6} {'相对原子质量':<12} {'贡献质量':<10}")
    lines.append("-" * 40)

    for elem, (count, mass, contribution) in details.items():
        lines.append(f"{elem:<6} {count:<6} {mass:<12.2f} {contribution:<10.2f}")

    lines.append("-" * 40)
    lines.append(f"{'总计':<6} {'':<6} {'':<12} {total:<10.2f}")
    return "\n".join(lines)


def equation_to_dict(equation_str):
    """
    将方程式字符串解析为反应物和生成物字典
    例如: "H2 + O2" 或 "H2O + CO2"
    返回: [{物质1: 系数1, ...}, {物质1: 系数1, ...}]
    """
    substances = []
    parts = equation_str.split('+')
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # 提取系数
        coef_str = ''
        i = 0
        while i < len(part) and (part[i].isdigit() or part[i] == '.'):
            coef_str += part[i]
            i += 1
        formula = part[i:].strip()
        coef = float(coef_str) if coef_str else 1
        substances.append((coef, formula))
    return substances


def normalize_equation(eq_str):
    """
    标准化化学方程式字符串
    统一箭头符号，去除多余空格
    """
    # 统一各种箭头
    arrows = ['→', '<-', '->', '=', '<=>', '⇌', '⟶', '⟵']
    arrow_found = '→'
    for arrow in arrows:
        if arrow in eq_str:
            arrow_found = arrow
            break

    parts = eq_str.split(arrow_found) if arrow_found in eq_str else [eq_str]
    if len(parts) != 2:
        return None, None, None

    left = parts[0].strip()
    right = parts[1].strip()
    return left, right, arrow_found


def split_reactants_products(eq_str):
    """
    将方程式拆分为反应物和生成物列表
    返回: ([(系数, 化学式), ...], [(系数, 化学式), ...])
    """
    left, right, _ = normalize_equation(eq_str)
    if left is None:
        return [], []

    reactants = []
    products = []

    for part in left.split('+'):
        part = part.strip()
        if not part:
            continue
        coef, formula = extract_coefficient(part)
        if formula:
            reactants.append((coef, formula))

    for part in right.split('+'):
        part = part.strip()
        if not part:
            continue
        coef, formula = extract_coefficient(part)
        if formula:
            products.append((coef, formula))

    return reactants, products


def extract_coefficient(expr):
    """
    从化学表达式中提取系数和化学式
    例如: "2H2O" -> (2, "H2O")
          "H2SO4" -> (1, "H2SO4")
          "5H2O" -> (5, "H2O")
    """
    expr = expr.strip()
    if not expr:
        return 1, ""

    coef_str = ''
    i = 0
    while i < len(expr) and expr[i].isdigit():
        coef_str += expr[i]
        i += 1

    coef = int(coef_str) if coef_str else 1
    formula = expr[i:].strip()
    return coef, formula


def equation_to_element_counts(eq_side):
    """
    将方程式一侧的化合物列表转换为元素计数
    eq_side: [(系数, 化学式), (系数, 化学式), ...]
    返回: Counter(元素: 总原子数)
    """
    total = Counter()
    for coef, formula in eq_side:
        counts = parse_formula(formula)
        for elem, count in counts.items():
            total[elem] += coef * count
    return total


def validate_formula(formula):
    """
    验证化学式是否合法
    """
    if not formula or not formula.strip():
        return False, "化学式为空"

    formula = formula.strip()
    # 检查是否包含有效元素符号
    counts = parse_formula(formula)
    if not counts:
        return False, "无法解析化学式"

    # 检查所有元素是否在原子质量表中
    unknown = [e for e in counts if e not in ATOMIC_MASSES]
    if unknown:
        return False, f"未知元素符号: {', '.join(unknown)}"

    return True, "化学式有效"


if __name__ == "__main__":
    # 测试
    test_formulas = ["H2O", "H2SO4", "Ca(OH)2", "Al2(SO4)3", "CuSO4·5H2O",
                     "NaCl", "CO2", "NH4NO3", "Fe2O3", "KMnO4"]
    for f in test_formulas:
        mass, details = calculate_molar_mass(f)
        print(f"{f}: 相对分子质量 = {mass}")
        for elem, (count, amass, contrib) in details.items():
            print(f"  {elem}: {count} × {amass} = {contrib:.2f}")
