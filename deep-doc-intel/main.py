import sys
import os
import json
from src.core.orchestrator import Orchestrator

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_file>")
        # Default for testing
        input_file = "input/sample_meeting.txt"
        if not os.path.exists(input_file):
            print(f"File {input_file} not found.")
            return
    else:
        input_file = sys.argv[1]

    orchestrator = Orchestrator()
    result = orchestrator.process_document(input_file)
    
    # Save output
    output_path = f"output/{os.path.basename(input_file).replace('.txt', '.json')}"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(result.json(indent=2))
    
    print(f"Successfully processed. Output saved to {output_path}")
    print(result.json(indent=2))

if __name__ == "__main__":
    main()
