"""
Logger Configuration

This module provides logging configuration for the application.
"""

import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime


def setup_logger(level: int = logging.INFO, log_file: str = None) -> logging.Logger:
    """
    Set up application logger with console and file handlers.
    
    Args:
        level: Logging level (default: INFO)
        log_file: Optional log file path
        
    Returns:
        Configured logger instance
    """
    
    # Create logger
    logger = logging.getLogger('mapping_automation')
    logger.setLevel(level)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        log_path = Path(log_file)
    else:
        # Default log file
        logs_dir = Path('logs')
        logs_dir.mkdir(exist_ok=True)
        log_path = logs_dir / f"mapping_automation_{datetime.now().strftime('%Y%m%d')}.log"
    
    # Ensure log directory exists
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Rotating file handler (10MB max, 5 backup files)
    file_handler = logging.handlers.RotatingFileHandler(
        log_path,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(detailed_formatter)
    logger.addHandler(file_handler)
    
    logger.info(f"Logger initialized - Level: {logging.getLevelName(level)}, Log file: {log_path}")
    
    return logger


def get_logger(name: str = None) -> logging.Logger:
    """
    Get logger instance.
    
    Args:
        name: Logger name (default: mapping_automation)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name or 'mapping_automation')