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
    """Get the path to a specific record's data."""
    return os.path.join(STATE_DIR, f"{record_id}.json")

def get_record_bytes_path(record_id):
    """Get the path to the stored bytes for a record."""
    return os.path.join(STATE_DIR, f"{record_id}.bytes")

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
            # Filter out excluded paths from traversal if necessary, 
            # but the obligation says "exact path policy". 
            # We check each file against the exclude list.
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, workspace_path)
                
                # Check if this exact relative path is excluded
                if rel_path in excludes:
                    continue
                
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    current_files[rel_path] = content
                except (UnicodeDecodeError, IOError):
                    # If we can't read as UTF-8 text, skip or handle? 
                    # Obligation says "Use UTF-8 text files for this study".
                    # We'll assume valid UTF-8.
                    pass

    # Save the record metadata
    record_data = {
        "id": record_id,
        "label": label,
        "files": current_files
    }
    
    record_path = get_record_path(record_id)
    with open(record_path, 'w', encoding='utf-8') as f:
        json.dump(record_data, f)
        
    # Save the bytes for the files to allow exact reproduction
    bytes_dir = os.path.join(STATE_DIR, "bytes", record_id)
    os.makedirs(bytes_dir, exist_ok=True)
    
    for rel_path, content in current_files.items():
        # Create directory structure in bytes storage
        file_bytes_path = os.path.join(bytes_dir, rel_path)
        os.makedirs(os.path.dirname(file_bytes_path), exist_ok=True)
        with open(file_bytes_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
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
        if filename.endswith('.json') and filename != 'exclude.json':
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
    first_files = first_data.get("files", {})
    
    # Load second record
    second_path = get_record_path(second_id)
    if not os.path.exists(second_path):
        raise ValueError(f"Record {second_id} not found")
    with open(second_path, 'r', encoding='utf-8') as f:
        second_data = json.load(f)
    second_files = second_data.get("files", {})
    
    # Get all unique paths
    all_paths = set(first_files.keys()) | set(second_files.keys())
    
    changes = {}
    
    for path in all_paths:
        before = first_files.get(path)
        after = second_files.get(path)
        
        # If both are present and equal, no change
        if before == after:
            continue
            
        # If one is present and the other is not, or they differ
        changes[path] = {
            "before": before,
            "after": after
        }
        
    return changes

def apply(record_id):
    """
    Apply a recorded state to the workspace.
    """
    record_path = get_record_path(record_id)
    if not os.path.exists(record_path):
        raise ValueError(f"Record {record_id} not found")
        
    with open(record_path, 'r', encoding='utf-8') as f:
        record_data = json.load(f)
        
    files = record_data.get("files", {})
    workspace_path = os.path.join(os.getcwd(), WORKSPACE_DIR)
    
    # Ensure workspace exists
    if not os.path.exists(workspace_path):
        os.makedirs(workspace_path)
        
    # Apply files
    for rel_path, content in files.items():
        file_path = os.path.join(workspace_path, rel_path)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'wb') as f:
            f.write(bytes.fromhex(content))
            f.write(content)
            
    # Note: The obligation says "keeps both records identifiable".
    # This implies we don't delete the record itself, just restore the workspace.
    # The "exclude" policy is applied *before* recording, so when applying,
    # we just restore the bytes that were recorded.
    
    return True

def exclude(path):
    """
    Set the exact-path policy before recording.
    """
    excludes = get_exclude_list()
    if path not in excludes:
        excludes.append(path)
    save_exclude_list(excludes)
    return True

def main():
    ensure_dirs()
    
    # Read one JSON object from stdin
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        print(json.dumps({"ok": False, "error": "Invalid JSON input"}))
        sys.exit(1)
        
    operation = input_data.get("operation")
    
    try:
        if operation == "record":
            label = input_data.get("label", "")
            record_id = record(label)
            print(json.dumps({"ok": True, "id": record_id}))
            
        elif operation == "history":
            records = history()
            print(json.dumps({"ok": True, "records": records}))
            
        elif operation == "compare":
            first_id = input_data.get("first")
            second_id = input_data.get("second")
            changes = compare(first_id, second_id)
            print(json.dumps({"ok": True, "changes": changes}))
            
        elif operation == "apply":
            record_id = input_data.get("id")
            apply(record_id)
            print(json.dumps({"ok": True}))
            
        elif operation == "exclude":
            path = input_data.get("path")
            exclude(path)
            print(json.dumps({"ok": True}))
            
        else:
            print(json.dumps({"ok": False, "error": "Unknown operation"}))
            
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}))

if __name__ == "__main__":
    main()
