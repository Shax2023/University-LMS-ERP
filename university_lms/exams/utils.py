def check_formula_equivalence(correct_formula: str, student_formula: str) -> bool:
    """Check if two mathematical formulas are equivalent using SymPy."""
    try:
        from sympy import sympify, simplify, Symbol
        from sympy.parsing.latex import parse_latex
        import sympy

        def parse_expr(expr_str):
            expr_str = expr_str.strip()
            if expr_str.startswith('\\') or '{' in expr_str or '^' in expr_str:
                try:
                    return parse_latex(expr_str)
                except Exception:
                    pass
            return sympify(expr_str)

        expr1 = parse_expr(correct_formula)
        expr2 = parse_expr(student_formula)
        diff = simplify(expr1 - expr2)
        return diff == 0
    except Exception:
        return correct_formula.strip() == student_formula.strip()
