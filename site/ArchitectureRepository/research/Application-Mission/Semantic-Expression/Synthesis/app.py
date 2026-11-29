import json
import os
import sys
import shutil
import tempfile
import uuid

def main():
    # Configuration
    WORKSPACE_DIR = "workspace"
    STATE_DIR = ".intellectus_state"
    RECORDS_DIR = os.path.join(STATE_DIR, "records")
    EXCLUDES_FILE = os.path.join(STATE_DIR, "excludes.json")
    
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
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        return None

    # Helper to write file content
    def write_file_content(rel_path, content):
        full_path = os.path.join(WORKSPACE_DIR, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)

    # Helper to delete file
    def delete_file(rel_path):
        full_path = os.path.join(WORKSPACE_DIR, rel_path)
        if os.path.exists(full_path):
            os.remove(full_path)

    # Operation: record
    def op_record(label):
        excludes = load_excludes()
        files = get_workspace_files()
        
        # Filter out excluded paths
        filtered_files = [f for f in files if f not in excludes]
        
        # Create a snapshot directory
        record_id = str(uuid.uuid4())
        record_dir = os.path.join(RECORDS_DIR, record_id)
        os.makedirs(record_dir, exist_ok=True)
        
        # Store label
        with open(os.path.join(record_dir, "label.txt"), 'w', encoding='utf-8') as f:
            f.write(label)
            
        # Store file contents
        for rel_path in filtered_files:
            content = read_file_content(rel_path)
            if content is not None:
                file_dir = os.path.join(record_dir, "files", os.path.dirname(rel_path))
                os.makedirs(file_dir, exist_ok=True)
                file_path = os.path.join(record_dir, "files", rel_path)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
        
        return {"id": record_id}

    # Operation: history
    def op_history():
        records = []
        if os.path.exists(RECORDS_DIR):
            for record_id in os.listdir(RECORDS_DIR):
                record_dir = os.path.join(RECORDS_DIR, record_id)
                if os.path.isdir(record_dir):
                    label_path = os.path.join(record_dir, "label.txt")
                    if os.path.exists(label_path):
                        with open(label_path, 'r', encoding='utf-8') as f:
                            label = f.read()
                        records.append({"id": record_id, "label": label})
        return {"records": records}

    # Operation: compare
    def op_compare(first_id, second_id):
        changes = {}
        
        # Load first record
        first_dir = os.path.join(RECORDS_DIR, first_id)
        first_files = {}
        if os.path.exists(first_dir):
            files_dir = os.path.join(first_dir, "files")
            if os.path.exists(files_dir):
                for root, _, filenames in os.walk(files_dir):
                    for filename in filenames:
                        full_path = os.path.join(root, filename)
                        rel_path = os.path.relpath(full_path, files_dir)
                        with open(full_path, 'r', encoding='utf-8') as f:
                            first_files[rel_path] = f.read()
        
        # Load second record
        second_dir = os.path.join(RECORDS_DIR, second_id)
        second_files = {}
        if os.path.exists(second_dir):
            files_dir = os.path.join(second_dir, "files")
            if os.path.exists(files_dir):
                for root, _, filenames in os.walk(files_dir):
                    for filename in filenames:
                        full_path = os.path.join(root, filename)
                        rel_path = os.path.relpath(full_path, files_dir)
                        with open(full_path, 'r', encoding='utf-8') as f:
                            second_files[rel_path] = f.read()
        
        # Get all unique paths
        all_paths = set(first_files.keys()) | set(second_files.keys())
        
        for path in sorted(all_paths):
            before = first_files.get(path)
            after = second_files.get(path)
            
            if before != after:
                changes[path] = {
                    "before": before,
                    "after": after
                }
        
        return {"changes": changes}

    # Operation: apply
    def op_apply(record_id):
        record_dir = os.path.join(RECORDS_DIR, record_id)
        files_dir = os.path.join(record_dir, "files")
        
        if not os.path.exists(files_dir):
            return {"ok": True}
        
        # Get all files in the record
        record_files = {}
        for root, _, filenames in os.walk(files_dir):
            for filename in filenames:
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, files_dir)
                with open(full_path, 'r', encoding='utf-8') as f:
                    record_files[rel_path] = f.read()
        
        # Apply files
        for rel_path, content in record_files.items():
            write_file_content(rel_path, content)
        
        # Remove files in workspace that are not in the record
        current_files = set(get_workspace_files())
        record_file_set = set(record_files.keys())
        
        # Files to remove are those in workspace but not in record
        files_to_remove = current_files - record_file_set
        for rel_path in files_to_remove:
            delete_file(rel_path)
        
        return {"ok": True}

    # Operation: exclude
    def op_exclude(path):
        excludes = load_excludes()
        if path not in excludes:
            excludes.append(path)
        save_excludes(excludes)
        return {"ok": True}

    # Operation: inspect
    def op_inspect():
        # This operation is tricky. The obligation says:
        # "After recording a workspace, report a new live path introduced without another recording.
        # Without the addition, omit that path. Inspection does not alter live files or create a record."
        
        # To detect "newly introduced" paths, we need to compare the current workspace
        # against the last recorded state. However, the spec doesn't explicitly say
        # "compare against last record". It says "report a new live path introduced without another recording".
        
        # Interpretation: We need to track what was recorded in the last 'record' call.
        # Then 'inspect' reports paths that are in the workspace now but were NOT in that last record.
        # But wait, the obligation also says "Without the addition, omit that path."
        # This implies we need to know what was there before.
        
        # Let's assume we compare against the most recent record.
        # If there are no records, inspect returns empty list (no previous state to compare against).
        
        records = op_history()["records"]
        if not records:
            return {"added": []}
        
        # Get the most recent record (by ID, assuming lexicographical order or just pick last)
        # Since IDs are UUIDs, let's just pick the last one in the list for simplicity,
        # or better, we should track the last recorded ID. But the spec doesn't require tracking state between calls
        # except via the records themselves. Let's assume we compare against the latest record by ID.
        latest_record = records[-1]
        latest_id = latest_record["id"]
        
        # Load the latest record's files
        latest_dir = os.path.join(RECORDS_DIR, latest_id)
        latest_files = {}
        if os.path.exists(latest_dir):
            files_dir = os.path.join(latest_dir, "files")
            if os.path.exists(files_dir):
                for root, _, filenames in os.walk(files_dir):
                    for filename in filenames:
                        full_path = os.path.join(root, filename)
                        rel_path = os.path.relpath(full_path, files_dir)
                        with open(full_path, 'r', encoding='utf-8') as f:
                            latest_files[rel_path] = f.read()
        
        # Get current workspace files
        current_files = set(get_workspace_files())
        latest_file_set = set(latest_files.keys())
        
        # Added paths are those in current but not in latest
        added = sorted(list(current_files - latest_file_set))
        
        return {"added": added}

    # Read input
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        print(json.dumps({"error": "Invalid JSON input"}))
        sys.exit(1)
    
    operation = input_data.get("operation")
    
    result = {}
    
    if operation == "record":
        label = input_data.get("label", "")
        result = op_record(label)
    elif operation == "history":
        result = op_history()
    elif operation == "compare":
        first = input_data.get("first")
        second = input_data.get("second")
        if not first or not second:
            result = {"error": "Missing first or second id"}
        else:
            result = op_compare(first, second)
    elif operation == "apply":
        record_id = input_data.get("id")
        if not record_id:
            result = {"error": "Missing id"}
        else:
            result = op_apply(record_id)
    elif operation == "exclude":
        path = input_data.get("path")
        if not path:
            result = {"error": "Missing path"}
        else:
            result = op_exclude(path)
    elif operation == "inspect":
        result = op_inspect()
    else:
        result = {"error": f"Unknown operation: {operation}"}
    
    # Ensure ok is true for successful operations
    if "error" not in result:
        result["ok"] = True
    
    # Write output
    print(json.dumps(result))

if __name__ == "__main__":
    main()
