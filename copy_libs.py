import shutil
import os

# Use absolute paths
base_dir = os.path.abspath("deep-doc-intel-autogen")
src_base = os.path.join(base_dir, "libs")
dst_base = base_dir

# List of packages to copy
items = [
    "autogen", 
    "pydantic", 
    "pydantic_core", 
    "dotenv", 
    "openai", 
    "tiktoken", 
    "typing_extensions.py",
    "annotated_types",
    "diskcache",
    "docker",
    "flaml",
    "termcolor"
]

print(f"Copying from {src_base} to {dst_base}")

if not os.path.exists(src_base):
    print(f"ERROR: Source directory {src_base} does not exist!")
    exit(1)

for item in items:
    s = os.path.join(src_base, item)
    d = os.path.join(dst_base, item)
    
    try:
        if os.path.exists(s):
            print(f"Copying {item}...")
            if os.path.isdir(s):
                if os.path.exists(d):
                    shutil.rmtree(d)
                shutil.copytree(s, d)
            else:
                shutil.copy2(s, d)
            print(f"Success: {item}")
        else:
            print(f"Warning: {item} not found in libs")
    except Exception as e:
        print(f"Failed to copy {item}: {e}")
