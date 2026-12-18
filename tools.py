import ast
import operator
from datetime import datetime

# The only math symbols the calculator is allowed to use
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _safe_power(base, exponent):
    """Stops huge powers like 9**9**9 from freezing the computer."""
    if abs(exponent) > 100:
        raise ValueError("Exponent is too large.")
    return base ** exponent


def _evaluate(node):
    """Works out the answer step by step from a parsed math expression."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow):
            return _safe_power(left, right)
        if type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.operand))
    raise ValueError("Unsupported expression.")


def calculator(expression: str) -> dict:
    """Calculates a math expression such as '(250 + 150) / 4'.

    Returns a dictionary so the agent can tell success from failure.
    """
    try:
        tree = ast.parse(expression, mode="eval")
        result = _evaluate(tree.body)
        return {"status": "success", "result": result}
    except ZeroDivisionError:
        return {"status": "error", "message": "Cannot divide by zero."}
    except Exception:
        return {
            "status": "error",
            "message": "Invalid math expression. Use only numbers and + - * / ** % ( ).",
        }


def get_current_datetime() -> dict:
    """Returns today's date, the day name and the current time."""
    now = datetime.now()
    return {
        "status": "success",
        "date": now.strftime("%Y-%m-%d"),
        "day": now.strftime("%A"),
        "time": now.strftime("%H:%M:%S"),
    }


def days_between_dates(start_date: str, end_date: str) -> dict:
    """Counts the days from start_date to end_date.

    Both dates must be written as YYYY-MM-DD, for example 2026-12-19.
    A negative result means end_date is in the past.
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        return {"status": "success", "days": (end - start).days}
    except ValueError:
        return {
            "status": "error",
            "message": "Dates must be in YYYY-MM-DD format, like 2026-12-19.",
        }