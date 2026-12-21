"""Bounded numeric expressions for loan risk scores."""
import ast
import math
import operator


_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    # Unlike integer exponentiation, math.pow cannot allocate unbounded integers.
    ast.Pow: math.pow,
}


def _number(node):
    match node:
        case ast.Constant(value=value) if type(value) in (int, float):
            result = value
        case ast.UnaryOp(op=ast.USub(), operand=operand):
            return -_number(operand)
        case ast.UnaryOp(op=ast.UAdd(), operand=operand):
            return _number(operand)
        case ast.BinOp(left=left, op=op, right=right) if type(op) in _OPERATORS:
            result = _OPERATORS[type(op)](_number(left), _number(right))
        case _:
            raise ValueError
    if not math.isfinite(result):
        raise ValueError
    return result


def calculate_risk_score(model):
    if not isinstance(model, str) or len(model) > 256:
        raise ValueError
    match ast.parse(model.strip()).body:
        case [ast.Assign(targets=[ast.Name(id="score")], value=expression)]:
            return _number(expression)
        case _:
            raise ValueError
