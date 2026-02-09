import sys
import os

libs_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "libs"))
print(f"Libs Path: {libs_path}")
sys.path.append(libs_path)

print("Sys Path:")
for p in sys.path:
    print(p)

print("\nLibs content:")
try:
    print(os.listdir(libs_path))
except Exception as e:
    print(e)

try:
    import autogen
    print("\nSUCCESS: autogen imported")
    print(autogen.__file__)
except ImportError as e:
    print(f"\nFAILURE: {e}")
