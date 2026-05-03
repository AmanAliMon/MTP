import os
import json
from datetime import datetime
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

class HTMLCapture:
    def __init__(self, html_dir="generated_html", enable_screenshots=True):
        self.html_dir = html_dir
        self.capture_dir = "generated_html"
        self.screenshot_dir = "screenshots"
        self.enable_screenshots = enable_screenshots  
        
        os.makedirs(self.html_dir, exist_ok=True)
        os.makedirs(self.capture_dir, exist_ok=True)
        
        if self.enable_screenshots:
            os.makedirs(self.screenshot_dir, exist_ok=True)
            if not PLAYWRIGHT_AVAILABLE:
                print("⚠️ Screenshots disabled. Install with: pip install playwright && playwright install chromium")
                self.enable_screenshots = False
    
    def find_html_files(self):
        """Find all HTML files in the directory"""
        html_files = []
        if os.path.exists(self.html_dir):
            for file in os.listdir(self.html_dir):
                if file.endswith(('.html', '.htm')):
                    html_files.append(os.path.join(self.html_dir, file))
        return html_files
    
    def take_screenshot_cross_platform(self, html_filepath):
     """Capture COMPLETE HTML page with desktop width"""
     if not self.enable_screenshots or not PLAYWRIGHT_AVAILABLE:
        return None
        
     try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            page.set_viewport_size({'width': 1366, 'height': 768})  # my laptop size
            
            file_url = f"file://{os.path.abspath(html_filepath)}"
            page.goto(file_url, wait_until='networkidle')
            
            base_name = os.path.basename(html_filepath).replace('.html', '').replace('.htm', '')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join(self.screenshot_dir, f"{base_name}_fullpage_{timestamp}.png")
            
            # SS
            page.screenshot(path=screenshot_path, full_page=True)
            browser.close()
            
            size_kb = os.path.getsize(screenshot_path) / 1024
            print(f"  📸 Full page screenshot (1920px width): {os.path.basename(screenshot_path)} ({size_kb:.1f} KB)")
            return screenshot_path
            
     except Exception as e:
        print(f"  ⚠️ Screenshot failed: {e}")
        return None
    def capture_html_content(self, filepath):
        """Capture complete content of an HTML file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # oculdve diable ss
            screenshot_path = None
            if self.enable_screenshots:
                screenshot_path = self.take_screenshot_cross_platform(filepath)
                if screenshot_path:
                    print(f"  📸 Screenshot: {os.path.basename(screenshot_path)}")
            
            capture_info = {
                'original_file': os.path.basename(filepath),
                'capture_time': datetime.now().isoformat(),
                'file_size': len(content),
                'content': content,
                'screenshot': screenshot_path
            }
            
            return capture_info
            
        except Exception as e:
            print(f"  ❌ Error capturing {filepath}: {e}")
            return None
    
    def capture_from_files(self, progress_callback=None):
     """Main method to capture HTML files"""
     html_files = self.find_html_files()
    
     if not html_files:
        print(f"⚠️ No HTML files found in '{self.html_dir}/'")
        return []
    
     total = len(html_files)
     print(f"\n📸 Capturing {total} HTML file(s)...")
    
     captured_results = []
    
     for i, html_file in enumerate(html_files):
        print(f"\n📄 {os.path.basename(html_file)}")
        capture_info = self.capture_html_content(html_file)
        if capture_info:
            captured_results.append({
                'file': html_file,
                'screenshot': capture_info.get('screenshot')
            })
        
        if progress_callback:
            percent = ((i + 1) / total) * 100
            progress_callback(percent) 
    
     return captured_results
    def get_view_results(self, html_filename):
        """Get complete results of a specific HTML view"""
        filepath = os.path.join(self.html_dir, html_filename)
        if os.path.exists(filepath):
            return self.capture_html_content(filepath)
        else:
            print(f"❌ View file {html_filename} not found!")
            return None

def create_sample_html():
    """Create sample HTML files for testing (cross-platform)"""
    os.makedirs("generated_html", exist_ok=True)
    
    samples = {
        "sample1.html": """<!DOCTYPE html>
<html>
<head><title>Sample 1</title></head>
<body><h1>Hello World</h1><p>This is a test</p></body>
</html>""",
        
        "sample2.html": """<!DOCTYPE html>
<html>
<head><title>Sample 2</title></head>
<body><h1>Dashboard</h1><div>Data here</div></body>
</html>"""
    }
    
    for filename, content in samples.items():
        filepath = os.path.join("generated_html", filename)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"✓ Created: {filename}")