"""Parse the literal next run from a transfer schedule."""
import ast
import math


def parse_next_run(rule):
    if not isinstance(rule, str) or len(rule) > 256:
        raise ValueError
    if not rule.strip():
        return None

    match ast.parse(rule.strip()).body:
        case [ast.Assign(targets=[ast.Name(id="next_run")], value=ast.Constant(value=value))]:
            if value is None or type(value) is str:
                return value
            if type(value) in (int, float) and math.isfinite(value):
                return value
    raise ValueError
