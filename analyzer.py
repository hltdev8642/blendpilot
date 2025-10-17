import ast

# Static analyzer for Python scripts
DANGEROUS_FUNCTIONS = [
    'subprocess', 'os.system', 'os.popen', 'eval', 'exec', 'open', '__import__',
    'socket', 'urllib', 'requests', 'http'  # Network calls
]

def analyze_script(code):
    """
    Analyze the script for dangerous operations.
    Returns list of warnings.
    """
    warnings = []
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func_name = get_func_name(node.func)
                if func_name in DANGEROUS_FUNCTIONS:
                    warnings.append(f"Dangerous function call: {func_name}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in DANGEROUS_FUNCTIONS:
                        warnings.append(f"Dangerous import: {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                if node.module in DANGEROUS_FUNCTIONS:
                    warnings.append(f"Dangerous import from: {node.module}")
    except SyntaxError as e:
        warnings.append(f"Syntax error: {e}")
    return warnings

def get_func_name(func):
    if isinstance(func, ast.Name):
        return func.id
    elif isinstance(func, ast.Attribute):
        return f"{get_func_name(func.value)}.{func.attr}"
    return str(func)

def is_safe(code):
    warnings = analyze_script(code)
    return len(warnings) == 0, warnings