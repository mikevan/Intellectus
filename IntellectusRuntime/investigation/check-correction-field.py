from pathlib import Path

original = Path(__file__).with_name("verify-expression.py")
source = original.read_text(encoding="utf-8")
source = source.replace('Application-Mission/Semantic-Expression"', 'Application-Mission/Semantic-Expression/Correction-05-Indented"')
source = source.replace('{"op": op, **data}', '{"operation": op, **data}')
source = source.replace('excluded.read_bytes() == b"private later\\n"',
                        '(excluded.is_file() and excluded.read_bytes() == b"private later\\n")')
source = source.replace('        checks["application_retains_history"]',
                        '        evidence.append({"restored_hex": included.read_bytes().hex(), '
                        '"excluded_exists": excluded.exists()})\n        checks["application_retains_history"]')
source = source.replace('"Verification.json"', '"Verification-Operation-Diagnostic.json"')
exec(compile(source, str(original), "exec"), {"__file__": str(original)})
