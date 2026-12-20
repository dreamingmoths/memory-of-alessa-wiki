from pathlib import Path

def as_string(s: str):
    return f"\"{s}\""

def as_percent(f: float):
    return f"{(100 * f):.2f}%"

def create_attr_list(attr_dict: dict):
    items = filter(lambda item : item[0] and item[1], attr_dict.items())
    return list(map(lambda kv : f"{kv[0].replace("_", "-")}={as_string(kv[1])}", items))

def ensure_path_and_write(output_path: str, contents: str):
    Path(output_path).parent.mkdir(exist_ok=True, parents=True)
    with open(output_path, "w") as f:
        f.write(contents)
