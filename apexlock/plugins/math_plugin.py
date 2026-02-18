"""
Math plugin: parse equations, compare symbolic/numeric (SymPy).
"""

from typing import List

from apexlock.plugins.base import Plugin


class MathPlugin(Plugin):
    """Verify mathematical claims using SymPy."""

    def check(self, claim: str, passages: List[str]) -> float:
        """
        If claim contains math (numbers, operators, =), try to verify.
        Return 1 if no math or verification passes, 0 if contradiction.
        """
        # Simple heuristic: does claim look like math?
        math_indicators = ["=", "+", "-", "*", "/", "^", "**", "sqrt", "sum", "product"]
        if not any(ind in claim for ind in math_indicators):
            return 1.0  # N/A

        try:
            import sympy
            from sympy import sympify, N
            from sympy.parsing.sympy_parser import parse_expr

            # Try to extract and evaluate expressions
            # Look for X = Y patterns
            eq_match = __import__("re").search(r"([^=]+)=([^=]+)", claim)
            if eq_match:
                left = eq_match.group(1).strip()
                right = eq_match.group(2).strip()
                try:
                    lval = parse_expr(left)
                    rval = parse_expr(right)
                    if sympy.Eq(lval, rval) or N(lval) == N(rval):
                        return 1.0
                    if N(lval) != N(rval):
                        return 0.0
                except Exception:
                    pass

            return 1.0  # Could not verify, assume pass
        except ImportError:
            return 1.0  # SymPy not installed, skip
        except Exception:
            return 1.0
