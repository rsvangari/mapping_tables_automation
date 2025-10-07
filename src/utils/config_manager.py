"""
Configuration Manager

This module handles loading and managing application configuration.
"""

import yaml
import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigManager:
    """Manager for application configuration."""
    
    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path) if config_path else Path('config/config.yaml')
        self.config = {}
        self.logger = logging.getLogger(__name__)
    
    def load_config(self) -> Dict[str, Any]:
        """
        Load configuration from file.
        
        Returns:
            Configuration dictionary
        """
        if not self.config_path.exists():
            self.logger.warning(f"Configuration file not found: {self.config_path}")
            self.logger.info("Using default configuration")
            return self._get_default_config()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                if self.config_path.suffix.lower() == '.json':
                    self.config = json.load(f)
                else:
                    self.config = yaml.safe_load(f) or {}
            
            self.logger.info(f"Configuration loaded from: {self.config_path}")
            
            # Merge with defaults
            default_config = self._get_default_config()
            self.config = self._merge_configs(default_config, self.config)
            
            return self.config
            
        except Exception as e:
            self.logger.error(f"Error loading configuration: {str(e)}")
            self.logger.info("Using default configuration")
            return self._get_default_config()
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """
        Save configuration to file.
        
        Args:
            config: Configuration to save (uses current config if None)
            
        Returns:
            True if successful, False otherwise
        """
        config_to_save = config or self.config
        
        try:
            # Ensure directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                if self.config_path.suffix.lower() == '.json':
                    json.dump(config_to_save, f, indent=2, ensure_ascii=False)
                else:
                    yaml.dump(config_to_save, f, default_flow_style=False, 
                             allow_unicode=True, indent=2)
            
            self.logger.info(f"Configuration saved to: {self.config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving configuration: {str(e)}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config_dict = self.config
        
        for k in keys[:-1]:
            if k not in config_dict:
                config_dict[k] = {}
            config_dict = config_dict[k]
        
        config_dict[keys[-1]] = value
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'excel': {
                'column_mappings': {
                    'source_table': ['source_table', 'source table', 'from_table', 'source'],
                    'target_table': ['target_table', 'target table', 'to_table', 'target'],
                    'source_column': ['source_column', 'source column', 'from_column', 'source_field'],
                    'target_column': ['target_column', 'target column', 'to_column', 'target_field'],
                    'data_type': ['data_type', 'datatype', 'type', 'data type'],
                    'transformation': ['transformation', 'transform', 'logic', 'business_logic'],
                    'business_rule': ['business_rule', 'business rule', 'rule', 'validation'],
                    'join_condition': ['join_condition', 'join condition', 'join', 'relationship'],
                    'filter_condition': ['filter_condition', 'filter condition', 'filter', 'where']
                }
            },
            'ollama': {
                'base_url': 'http://localhost:11434',
                'timeout': 300,
                'max_retries': 3,
                'retry_delay': 2,
                'temperature': 0.1,
                'top_p': 0.9,
                'max_tokens': 4000
            },
            'sql_generation': {
                'include_comments': True,
                'validate_syntax': True,
                'optimize_for_performance': True,
                'sql_dialect': 'standard',
                'output_format': 'sql'
            },
            'logging': {
                'level': 'INFO',
                'log_file': None
            }
        }
    
    def _merge_configs(self, default: Dict[str, Any], user: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge user configuration with default configuration.
        
        Args:
            default: Default configuration
            user: User configuration
            
        Returns:
            Merged configuration
        """
        merged = default.copy()
        
        for key, value in user.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configs(merged[key], value)
            else:
                merged[key] = value
        
        return merged
    
    def validate_config(self) -> list:
        """
        Validate configuration and return list of issues.
        
        Returns:
            List of validation issues
        """
        issues = []
        
        # Validate Ollama configuration
        ollama_config = self.get('ollama', {})
        if not ollama_config.get('base_url'):
            issues.append("Ollama base_url is not configured")
        
        if ollama_config.get('timeout', 0) <= 0:
            issues.append("Ollama timeout must be positive")
        
        # Validate SQL generation configuration
        sql_config = self.get('sql_generation', {})
        valid_dialects = ['standard', 'mysql', 'postgresql', 'oracle', 'sqlserver']
        if sql_config.get('sql_dialect') not in valid_dialects:
            issues.append(f"Invalid SQL dialect. Must be one of: {valid_dialects}")
        
        valid_formats = ['sql', 'view', 'procedure']
        if sql_config.get('output_format') not in valid_formats:
            issues.append(f"Invalid output format. Must be one of: {valid_formats}")
        
        return issues