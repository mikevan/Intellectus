```python
import json
import os
import sys
import uuid
import shutil

# Configuration
WORKSPACE_DIR = "workspace"
STATE_DIR = ".intellectus_state"

def ensure_dirs():
    """Ensure workspace and state directories exist."""
    if not os.path.exists(WORKSPACE_DIR):
        os.makedirs(WORKSPACE_DIR)
    if not os.path.exists(STATE_DIR):
        os.makedirs(STATE_DIR)

def get_exclude_list():
    """Read the current exclude policy."""
    exclude_file = os.path.join(STATE_DIR, "exclude.json")
    if os.path.exists(exclude_file):
        with open(exclude_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_exclude_list(excludes):
    """Save the exclude policy."""
    exclude_file = os.path.join(STATE_DIR, "exclude.json")
    with open(exclude_file, 'w', encoding='utf-8') as f:
        json.dump(excludes, f)

def get_record_path(record_id):
    """Get the path to a specific record's metadata."""
    return os.path.join(STATE_DIR, f"meta_{record_id}.json")

def get_record_bytes_dir(record_id):
    """Get the path to the directory storing raw bytes for a record."""
    return os.path.join(STATE_DIR, "bytes", record_id)

def record(label):
    """
    Record the current state of the workspace.
    Returns a unique ID.
    """
    record_id = str(uuid.uuid4())
    excludes = get_exclude_list()
    
    # Collect current file states
    current_files = {}
    workspace_path = os.path.join(os.getcwd(), WORKSPACE_DIR)
    
    if os.path.exists(workspace_path):
        for root, dirs, files in os.walk(workspace_path):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, workspace_path)
                
                # Check if this exact relative path is excluded
                if rel_path in excludes:
                    continue
                
                try:
                    # Read as binary to preserve exact bytes (including line endings)
                    with open(full_path, 'rb') as f:
                        content_bytes = f.read()
                    # Store as base64 or similar to preserve exact bytes in JSON?
                    # The obligation says "Use UTF-8 text files for this study".
                    # However, the counterexample shows hex differences in line endings (0d0a vs 0a).
                    # JSON strings are Unicode. If we read as text, we might normalize line endings depending on platform.
                    # To preserve "exact bytes", we should store the raw bytes.
                    # But the interface expects text values in compare/apply?
                    # "compare ... returns changes ... with {before,after} text values"
                    # "apply ... reproduces its exact bytes"
                    # This implies we must store the raw bytes internally, but present them as text for comparison?
                    # Or perhaps the "text values" in compare are just the decoded strings, but apply uses the stored bytes.
                    # Let's store raw bytes in a separate file to ensure exact reproduction.
                    current_files[rel_path] = content_bytes
                except (IOError, OSError):
                    pass

    # Save the record metadata
    record_data = {
        "id": record_id,
        "label": label,
        "files": list(current_files.keys()) # Store keys only in metadata
    }
    
    record_path = get_record_path(record_id)
    with open(record_path, 'w', encoding='utf-8') as f:
        json.dump(record_data, f)
        
    # Save the raw bytes for the files to allow exact reproduction
    bytes_dir = get_record_bytes_dir(record_id)
    os.makedirs(bytes_dir, exist_ok=True)
    
    for rel_path, content_bytes in current_files.items():
        # Create directory structure in bytes storage
        file_bytes_path = os.path.join(bytes_dir, rel_path)
        os.makedirs(os.path.dirname(file_bytes_path), exist_ok=True)
        with open(file_bytes_path, 'wb') as f:
            f.write(content_bytes)
            
    return record_id

def history():
    """
    Return all recorded references.
    """
    records = []
    state_path = os.path.join(os.getcwd(), STATE_DIR)
    
    if not os.path.exists(state_path):
        return records
        
    for filename in os.listdir(state_path):
        if filename.startswith("meta_") and filename.endswith(".json"):
            record_path = os.path.join(state_path, filename)
            try:
                with open(record_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                records.append({
                    "id": data["id"],
                    "label": data["label"]
                })
            except (json.JSONDecodeError, KeyError):
                continue
                
    return records

def compare(first_id, second_id):
    """
    Compare two recorded states.
    Returns changes keyed by relative file path.
    """
    # Load first record
    first_path = get_record_path(first_id)
    if not os.path.exists(first_path):
        raise ValueError(f"Record {first_id} not found")
    with open(first_path, 'r', encoding='utf-8') as f:
        first_data = json.load(f)
    first_files = first_data.get("files", [])
    
    # Load second record
    second_path = get_record_path(second_id)
