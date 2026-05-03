import json
import os
import sys
import importlib.util
from pathlib import Path
import fubam 
from html_capture import HTMLCapture
from code_saver import CodeSaver
from csvr import select_contacts_as_dict

Compiler = fubam.Fubam()

class PluginSystem:
    def __init__(self):
        self.plugins_dir = "plugins"
        self.results_dir = "results"
        self._setup_directories()
        
    def _setup_directories(self):
        """Create necessary directories if they don't exist"""
        os.makedirs(self.plugins_dir, exist_ok=True)
        os.makedirs(self.results_dir, exist_ok=True)
        
    def load_plugin_config(self, config_file="plugin_config.json"):
        """Read JSON file and find associated py files"""
        if not os.path.exists(config_file):
            print(f"Config file {config_file} not found!")
            return []
            
        with open(config_file, 'r') as f:
            config = json.load(f)
            
        plugins_to_run = []
        
        for plugin in config.get('plugins', []):
            plugin_name = plugin.get('name')
            plugin_file = plugin.get('file')
            
            if plugin_file and os.path.exists(plugin_file):
                plugins_to_run.append({
                    'name': plugin_name,
                    'file': plugin_file,
                    'config': plugin.get('config', {})
                })
                print(f"✓ Found plugin: {plugin_name} ({plugin_file})")
            else:
                print(f"✗ Plugin file not found: {plugin_file}")
                
        return plugins_to_run
    
    def execute_plugin(self, plugin_info):
        """Execute a plugin if it exists in py form"""
        plugin_path = plugin_info['file']
        
        try:
            spec = importlib.util.spec_from_file_location(
                plugin_info['name'], 
                plugin_path
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            if hasattr(module, 'run'):
                result = module.run(plugin_info['config'])
                print(f"✓ Plugin '{plugin_info['name']}' executed successfully")
                return result
            else:
                print(f"✗ Plugin '{plugin_info['name']}' has no 'run' function")
                return None
                
        except Exception as e:
            print(f"✗ Error executing plugin '{plugin_info['name']}': {e}")
            return None
    
    def run_plugins(self):
        """Execute all plugins in sequence"""
        print("\n=== Running Plugins ===")
        plugins = self.load_plugin_config()
        results = []
        
        for plugin in plugins:
            result = self.execute_plugin(plugin)
            results.append({
                'plugin': plugin['name'],
                'result': result
            })
            
        return results

class MainSystem:
    def __init__(self, datapath="leadset1.csv", template="temp1"):
        self.plugin_system = PluginSystem()
        self.html_capture = HTMLCapture()
        self.code_saver = CodeSaver()
        self.datapath = datapath
        self.template = template
        
    def run_phase3(self, progress_callback=None):
        """Run HTML capture with progress updates"""
        print("\n=== Phase 3: HTML Capture ===")
        return self.html_capture.capture_from_files(progress_callback=progress_callback)
    def run_phase2(self):
        """Second: Run plugins"""
        return self.plugin_system.run_plugins()
        
    def run_phase1(self):
        """Third: Save code to HTML files"""
        print("\n=== Phase 1: Save Code to HTML ===")
        
        contacts = select_contacts_as_dict(self.datapath)
        
        mockups = [
            {'id': b["Name"], 'code': Compiler.renderTemplate(self.template.strip(), resources={"name": b["Name"], "phone": b["Phone"]})} 
            for b in contacts
        ]
        
        saved_files = []
        for mockup in mockups:
            saved_file = self.code_saver.save_html_by_id(mockup['id'], mockup['code'])
            if saved_file:
                saved_files.append(saved_file)
        print(f"Generated {len(mockups)} HTML files")
        return saved_files
        
    def run_all(self, progress_callback=None):

        """Execute everything in order"""
        print("=== System Started ===\n")
        
        captured = self.run_phase1()
        
        plugin_results = self.run_phase2()
        saved_files = self.run_phase3(progress_callback=progress_callback)
        
        print("\n=== Execution Summary ===")
        print(f"HTML files generated: {len(captured)}")
        print(f"Plugins executed: {len(plugin_results)}")
        print(f"HTML files captured: {len(saved_files)}")
        print("\n=== System Finished ===")
        
        return {
            'captured': captured,
            'plugins': plugin_results,
            'saved': saved_files
        }

if __name__ == "__main__":
    system = MainSystem(datapath="leadset1.csv", template="temp1")
    results = system.run_all()