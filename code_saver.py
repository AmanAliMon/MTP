import os
import re
from datetime import datetime
from pathlib import Path

class CodeSaver:
    def __init__(self, output_dir="generated_html"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
    def save_html_by_id(self, mockup_id, code_content, template=None):
        """Save code into HTML with specific mockup ID"""
        if not code_content:
            print(f"No code content provided for mockup {mockup_id}")
            return None
                    
        safe_id = re.sub(r'[^a-zA-Z0-9_]', '_', mockup_id)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{safe_id}_{timestamp}.html"
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code_content)
            print(f"✓ Saved mockup '{mockup_id}' to: {filepath}")
            return filepath
        except Exception as e:
            print(f"✗ Error saving mockup '{mockup_id}': {e}")
            return None
    
    def save_multiple_mockups(self, mockups_dict):
        """Save multiple mockups from a dictionary"""
        saved_files = []
        for mockup_id, code_content in mockups_dict.items():
            saved_file = self.save_html_by_id(mockup_id, code_content)
            if saved_file:
                saved_files.append(saved_file)
        return saved_files
    
    def update_existing_mockup(self, mockup_id, new_content, existing_file=None):
        """Update an existing mockup HTML file"""
        if existing_file and os.path.exists(existing_file):
            return self.save_html_by_id(mockup_id, new_content)
        else:
            return self.save_html_by_id(mockup_id, new_content)