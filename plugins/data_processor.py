import os
import json
from datetime import datetime

def run(config):
    """Plugin for processing data files"""
    print(f"Running data processor with config: {config}")
    
    input_dir = config.get('input_dir', './data')
    output_dir = config.get('output_dir', './results')
    
    os.makedirs(output_dir, exist_ok=True)
    
    processed_files = []
    
    if os.path.exists(input_dir):
        for file in os.listdir(input_dir):
            if file.endswith('.txt'):
                filepath = os.path.join(input_dir, file)
                with open(filepath, 'r') as f:
                    content = f.read()
                
                processed = {
                    'file': file,
                    'size': len(content),
                    'words': len(content.split()),
                    'processed_at': datetime.now().isoformat()
                }
                processed_files.append(processed)
                
                output_file = os.path.join(output_dir, f"processed_{file}.json")
                with open(output_file, 'w') as f:
                    json.dump(processed, f, indent=2)
    
    return {
        'status': 'success',
        'files_processed': len(processed_files),
        'processed_files': processed_files
    }