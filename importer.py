import requests
import os
import tempfile
import bpy
import magic  # For file type detection, if available

# Asset importer
ALLOWED_TYPES = ['.blend', '.obj', '.fbx', '.png', '.jpg']
MAX_SIZE = 50 * 1024 * 1024  # 50MB

def validate_asset(url, sha256=None):
    """
    Download and validate asset.
    """
    try:
        response = requests.get(url, stream=True)
        if response.status_code != 200:
            return False, "Download failed"

        size = 0
        content = b""
        for chunk in response.iter_content(chunk_size=8192):
            size += len(chunk)
            content += chunk
            if size > MAX_SIZE:
                return False, "File too large"

        # Check file type
        # Using magic if available, else extension
        ext = os.path.splitext(url)[1].lower()
        if ext not in ALLOWED_TYPES:
            return False, "Invalid file type"

        # Placeholder for hash check
        if sha256:
            import hashlib
            if hashlib.sha256(content).hexdigest() != sha256:
                return False, "Hash mismatch"

        return True, content
    except Exception as e:
        return False, str(e)

def import_asset(content, filename):
    """
    Import asset into Blender.
    """
    ext = os.path.splitext(filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        if ext == '.blend':
            bpy.ops.wm.open_mainfile(filepath=tmp_path)
        elif ext == '.obj':
            bpy.ops.import_scene.obj(filepath=tmp_path)
        elif ext == '.fbx':
            bpy.ops.import_scene.fbx(filepath=tmp_path)
        elif ext in ['.png', '.jpg']:
            bpy.ops.image.open(filepath=tmp_path)
        else:
            return False, "Unsupported format"
        return True, "Imported successfully"
    except Exception as e:
        return False, str(e)
    finally:
        os.unlink(tmp_path)