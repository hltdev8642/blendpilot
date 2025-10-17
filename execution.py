from .analyzer import is_safe

# Safe execution harness
def execute_script(code, context):
    """
    Execute the script in Blender context.
    Note: This is not fully sandboxed; use with caution.
    """
    try:
        # Execute with access to module globals (including bpy) and local context
        exec(code, globals(), {"context": context})
        return True, "Executed successfully"
    except Exception as e:
        return False, str(e)

def approve_and_execute(code, context):
    """
    Placeholder for approval dialog.
    In real, show dialog with code and warnings.
    """
    safe, warnings = is_safe(code)
    if not safe:
        return False, f"Script not safe: {warnings}"
    return execute_script(code, context)