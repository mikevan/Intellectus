```python
import json
import os
import sys
import uuid

def main():
    # Configuration
    WORKSPACE_DIR = "workspace"
    STATE_DIR = ".intellectus_state"
    RECORDS_DIR = os.path.join(STATE_DIR, "records")
    EXCLUDES_FILE = os.path.join(STATE_DIR, "excludes.json")
    LAST_RECORD_ID_FILE = os.path.join(STATE_DIR, "last_record_id.txt")

    # Ensure state directories exist
    os.makedirs(RECORDS_DIR, exist_ok=True)

    # Load excludes policy
    def load_excludes():
        if os.path.exists(EXCLUDES_FILE):
            with open(EXCLUDES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    # Save excludes policy
    def save_excludes(excludes):
        with open(EXCLUDES_FILE, 'w', encoding='utf-8') as f:
            json.dump(excludes, f)

    # Helper to get all relative file paths in workspace
    def get_workspace_files():
        files = []
        if not os.path.exists(WORKSPACE_DIR):
            return files
        for root, _, filenames in os.walk(WORKSPACE_DIR):
            for filename in filenames:
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, WORKSPACE_DIR)
                files.append(rel_path)
        return sorted(files)

    # Helper to read file content
    def read_file_content(rel_path):
        full_path = os.path.join(WORKSPACE_DIR, rel_path)
        if os.path.exists(full_path):
            with open(full_path, 'rb') as f:
                return f.read()
        return None

    # Helper to write file content
    def write_file_content(rel_path, content):
        full_path = os.path.join(WORKSPACE_DIR, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'wb') as f:
            f.write(content)

    # Helper to delete file
    def delete_file(rel_path):
        full_path = os.path.join(WORKSPACE_DIR, rel_path)
        if os.path.exists(full_path):
            os.remove(full_path)

    # Helper to read record files
    def read_record_files(record_dir):
        files = {}
        files_dir = os.path.join(record_dir, "files")
        if os.path.exists(files_dir):
            for root, _, filenames in os.walk(files_dir):
                for filename in filenames:
                    full_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(full_path, files_dir)
                    with open(full_path, 'rb') as f:
                        files[rel_path] = f.read()
