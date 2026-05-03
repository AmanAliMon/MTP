import json
import os

def run(config):
    """Example plugin that processes data"""
    print(f"Running sample plugin with config: {config}")
    
    message = config.get('message', 'No message provided')
    debug = config.get('debug', False)
    
    if debug:
        print(f"Debug mode enabled. Message: {message}")
    
    result = {
        'status': 'success',
        'message': message,
        'processed_data': [1, 2, 3, 4, 5],
        'plugin_version': '1.0.0'
    }
    
    return result