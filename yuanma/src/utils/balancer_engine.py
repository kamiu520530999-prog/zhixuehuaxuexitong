"""
化学方程式配平引擎 - 使用高斯消元法（线性代数）配平化学方程式
"""
import math
from fractions import Fraction
from collections import Counter
from .chem_parser import parse_formula


def gcd_list(numbers):
    """计算一组数的最大公约数"""
    from math import gcd
    result = abs(numbers[0])
    for n in numbers[1:]:
        result = gcd(result, abs(n))
        if result == 1:
            break
    return result


def lcm(a, b):
    """计算最小公倍数"""
    return abs(a * b) // math.gcd(a, b)


def solve_linear_system(matrix):
    """
    使用高斯消元法求解齐次线性方程组
    matrix: 增广矩阵 (最后一列是0)
    返回: 解向量（整数，最小正整数解）
    """
    if not matrix or not matrix[0]:
        return []

    rows = len(matrix)
    cols = len(matrix[0])

    # 转为Fraction以保持精度
    M = [[Fraction(x) for x in row] for row in matrix]

    rank = 0
    pivot_cols = []

    for c in range(cols - 1):  # 最后一列是0（齐次方程）
        # 寻找主元
        pivot_row = None
        for r in range(rank, rows):
            if M[r][c] != 0:
                pivot_row = r
                break

        if pivot_row is None:
            continue

        # 交换行
        M[rank], M[pivot_row] = M[pivot_row], M[rank]
        pivot_cols.append(c)

        # 归一化主元行
        pivot_val = M[rank][c]
        for j in range(c, cols):
            M[rank][j] /= pivot_val

        # 消去其他行
        for r in range(rows):
            if r != rank and M[r][c] != 0:
                factor = M[r][c]
                for j in range(c, cols):
                    M[r][j] -= factor * M[rank][j]

        rank += 1
        if rank >= rows:
            break

    # 未知数个数
    num_vars = cols - 1
    free_vars = [c for c in range(num_vars) if c not in pivot_cols]

    if not free_vars:
        # 唯一解（零解），这种情况不应该发生在化学方程式中
        return [1] * num_vars

    # 取第一个自由变量为1，其余为0，得到一个特解
    solution = [Fraction(0)] * num_vars

    # 为简化，设最后一个自由变量为1
    fv = free_vars[-1]
    solution[fv] = Fraction(1)

    # 回代求基本变量
    for i in range(len(pivot_cols) - 1, -1, -1):
        pc = pivot_cols[i]
        val = Fraction(0)
        for j in range(pc + 1, num_vars):
            val -= M[i][j] * solution[j]
        solution[pc] = val

    # 转化为整数（乘以最小公倍数）
    # 找到所有分母的最小公倍数
    denominators = []
    for s in solution:
        if s.denominator != 1:
            denominators.append(s.denominator)

    if denominators:
        mult = denominators[0]
        for d in denominators[1:]:
            mult = lcm(mult, d)
        solution = [int(s * mult) for s in solution]
    else:
        solution = [int(s) for s in solution]

    # 确保所有数为正
    if any(s < 0 for s in solution):
        # 如果有负数，尝试翻转符号
        if all(s <= 0 for s in solution):
            solution = [-s for s in solution]
        else:
            # 有正有负，尝试调整自由变量
            # 简单的做法：找到绝对值最小的非零解
            pass

    # 约简：除以最大公约数
    g = gcd_list([abs(s) for s in solution if s != 0])
    if g > 1:
        solution = [s // g for s in solution]

    # 确保第一个系数为正
    first_nonzero = next((s for s in solution if s != 0), 0)
    if first_nonzero < 0:
        solution = [-s for s in solution]

    return solution


def balance_equation(reactants_list, products_list):
    """
    配平化学方程式
    reactants_list: [(系数占位, 化学式), ...]  系数通常为1
    products_list: [(系数占位, 化学式), ...]

    返回: (成功?, 配平后的系数列表, 步骤说明)
    系数列表: [反应物1系数, 反应物2系数, ..., 生成物1系数, 生成物2系数, ...]
    """
    steps = []

    # 收集所有物质
    all_substances = []
    for _, formula in reactants_list:
        all_substances.append(('R', formula))
    for _, formula in products_list:
        all_substances.append(('P', formula))

    if len(all_substances) < 2:
        return False, [], "方程式至少需要两种物质"

    # 收集所有涉及的元素
    all_elements = set()
    for _, formula in all_substances:
        counts = parse_formula(formula)
        all_elements.update(counts.keys())

    all_elements = sorted(all_elements)
    num_substances = len(all_substances)

    if num_substances == 0 or len(all_elements) == 0:
        return False, [], "方程式无效"

    steps.append(f"步骤1: 确定参与反应的元素: {', '.join(all_elements)}")
    steps.append(f"步骤2: 列出所有物质 ({num_substances}个)")

    # 构建矩阵: 每个元素一行，每个物质一列
    # 反应物系数为正，生成物系数为负
    # 方程: sum(c_i * a_ij) = 0，求c_i
    matrix = []
    for elem in all_elements:
        row = []
        for side, formula in all_substances:
            counts = parse_formula(formula)
            count = counts.get(elem, 0)
            if side == 'R':
                row.append(count)   # 反应物: +c * count
            else:
                row.append(-count)  # 生成物: -c * count
        row.append(0)  # 齐次方程，右侧为0
        matrix.append(row)

    steps.append(f"步骤3: 根据原子守恒建立线性方程组（{len(all_elements)}个方程，{num_substances}个未知数）")

    # 求解
    solution = solve_linear_system(matrix)

    if not solution or all(s == 0 for s in solution):
        return False, [], "无法配平方程式"

    # 确保所有系数为正
    if any(s <= 0 for s in solution):
        # 尝试翻转符号
        solution = [-s for s in solution]
        if any(s <= 0 for s in solution):
            return False, [], "配平失败：无法得到正整数解"

    # 检查解是否有效（最大公约数约简）
    g = gcd_list([s for s in solution if s != 0])
    if g > 1:
        solution = [s // g for s in solution]

    # 验证配平结果
    reactant_counts = Counter()
    product_counts = Counter()

    num_reactants = len(reactants_list)
    for i, (side, formula) in enumerate(all_substances):
        coef = solution[i]
        counts = parse_formula(formula)
        for elem, count in counts.items():
            if side == 'R':
                reactant_counts[elem] += coef * count
            else:
                product_counts[elem] += coef * count

    balanced = True
    for elem in all_elements:
        if reactant_counts.get(elem, 0) != product_counts.get(elem, 0):
            balanced = False
            break

    if not balanced:
        return False, [], "配平验证失败"

    steps.append(f"步骤4: 使用高斯消元法求解齐次线性方程组")
    steps.append(f"步骤5: 得到最小正整数解: {solution}")
    steps.append(f"步骤6: 验证原子守恒 - 配平成功！")

    return True, solution, "\n".join(steps)


def format_balanced_equation(reactants_list, products_list, coefficients):
    """
    格式化配平后的方程式
    """
    num_reactants = len(reactants_list)

    # 反应物
    reactant_parts = []
    for i, (_, formula) in enumerate(reactants_list):
        coef = coefficients[i]
        if coef == 1:
            reactant_parts.append(formula)
        else:
            reactant_parts.append(f"{coef}{formula}")

    # 生成物
    product_parts = []
    for i, (_, formula) in enumerate(products_list):
        coef = coefficients[num_reactants + i]
        if coef == 1:
            product_parts.append(formula)
        else:
            product_parts.append(f"{coef}{formula}")

    left = " + ".join(reactant_parts)
    right = " + ".join(product_parts)
    return f"{left} → {right}"


def get_balance_steps_description(reactants_list, products_list, coefficients):
    """
    生成配平步骤的详细说明（观察法辅助说明）
    """
    steps = []
    all_elements = set()
    for _, formula in reactants_list + products_list:
        counts = parse_formula(formula)
        all_elements.update(counts.keys())

    steps.append("配平过程解析：")
    steps.append("")
    steps.append("1. 列出方程式两边的所有物质")
    reactant_strs = []
    for _, f in reactants_list:
        counts = parse_formula(f)
        elem_str = ", ".join([f"{e}{n}" for e, n in sorted(counts.items())])
        reactant_strs.append(f"  {f}（含 {elem_str}）")
    steps.extend(reactant_strs)
    steps.append("  ---→")
    product_strs = []
    for _, f in products_list:
        counts = parse_formula(f)
        elem_str = ", ".join([f"{e}{n}" for e, n in sorted(counts.items())])
        product_strs.append(f"  {f}（含 {elem_str}）")
    steps.extend(product_strs)
    steps.append("")

    num_reactants = len(reactants_list)
    # 计算每边各元素的总数
    left_elements = Counter()
    right_elements = Counter()
    for i, (_, formula) in enumerate(reactants_list):
        coef = coefficients[i]
        counts = parse_formula(formula)
        for elem, count in counts.items():
            left_elements[elem] += coef * count
    for i, (_, formula) in enumerate(products_list):
        coef = coefficients[num_reactants + i]
        counts = parse_formula(formula)
        for elem, count in counts.items():
            right_elements[elem] += coef * count

    steps.append("2. 配平后各方元素原子数：")
    steps.append(f"  {'元素':<6} {'反应物侧':<10} {'生成物侧':<10} {'是否平衡':<8}")
    steps.append("  " + "-" * 40)
    for elem in sorted(all_elements):
        lc = left_elements.get(elem, 0)
        rc = right_elements.get(elem, 0)
        ok = "✓" if lc == rc else "✗"
        steps.append(f"  {elem:<6} {lc:<10} {rc:<10} {ok:<8}")

    steps.append("")
    steps.append("3. 最终配平系数采用线性代数法（高斯消元）求得最小正整数解。")

    return "\n".join(steps)


if __name__ == "__main__":
    # 测试
    test_cases = [
        ([(1, "H2"), (1, "O2")], [(1, "H2O")]),
        ([(1, "Fe"), (1, "O2")], [(1, "Fe2O3")]),
        ([(1, "Al"), (1, "HCl")], [(1, "AlCl3"), (1, "H2")]),
        ([(1, "C2H5OH"), (1, "O2")], [(1, "CO2"), (1, "H2O")]),
        ([(1, "KMnO4")], [(1, "K2MnO4"), (1, "MnO2"), (1, "O2")]),
    ]

    for reactants, products in test_cases:
        success, coefs, steps = balance_equation(reactants, products)
        if success:
            eq = format_balanced_equation(reactants, products, coefs)
            print(f"✓ {eq}")
        else:
            print(f"✗ 配平失败: {steps}")
