import logging
import os
from datetime import datetime

def run(config):
    """Plugin for logging system events"""
    
    log_level = config.get('log_level', 'INFO')
    log_file = config.get('log_file', 'plugin.log')
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Logger plugin initialized")
    
    logger.debug("Debug message (if enabled)")
    logger.info(f"Log file: {log_file}")
    logger.warning("Warning message example")
    
    return {
        'status': 'success',
        'log_file': log_file,
        'log_level': log_level,
        'events_logged': 3
    }