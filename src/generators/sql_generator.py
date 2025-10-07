"""
SQL Generator

This module handles the generation of SQL scripts using Ollama AI models.
It processes mapping data and generates dashboard/reporting SQL scripts.
"""

import logging
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

from ..ai.ollama_client import OllamaClient


class SQLGenerator:
    """Generator for SQL scripts from mapping data."""
    
    def __init__(self, ollama_client: OllamaClient, config: Dict[str, Any] = None):
        self.ollama_client = ollama_client
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Configuration options
        self.include_comments = self.config.get('include_comments', True)
        self.validate_syntax = self.config.get('validate_syntax', True)
        self.optimize_for_performance = self.config.get('optimize_for_performance', True)
        self.sql_dialect = self.config.get('sql_dialect', 'standard')
        self.output_format = self.config.get('output_format', 'sql')  # sql, view, procedure
        
        self.logger.info("Initialized SQL Generator")
    
    def generate_scripts(self, mapping_data: List[Dict[str, Any]], input_file_name: str = None) -> Dict[str, str]:
        """
        Generate SQL scripts from mapping data.
        
        Args:
            mapping_data: List of mapping dictionaries
            input_file_name: Name of the input Excel file (without extension) to use for output naming
            
        Returns:
            Dictionary with script names as keys and SQL content as values
        """
        self.logger.info(f"Generating SQL scripts for {len(mapping_data)} mappings")
        
        # Check Ollama availability
        if not self.ollama_client.check_model_availability():
            self.logger.warning("Ollama model not available, attempting to pull...")
            if not self.ollama_client.pull_model():
                raise RuntimeError("Failed to initialize Ollama model")
        
        generated_scripts = {}
        
        for i, mapping in enumerate(mapping_data):
            mapping_name = mapping.get('name', f'mapping_{i+1}')
            self.logger.info(f"Processing mapping: {mapping_name}")
            
            try:
                # Generate SQL script
                sql_script = self._generate_single_script(mapping)
                
                if sql_script:
                    # Post-process the script
                    processed_script = self._post_process_script(sql_script, mapping)
                    
                    # Validate if enabled
                    if self.validate_syntax:
                        validation_result = self.ollama_client.validate_sql_syntax(processed_script)
                        if not validation_result.get('is_valid', True):
                            self.logger.warning(f"SQL validation issues for {mapping_name}: "
                                              f"{validation_result.get('errors', [])}")
                    
                    # Generate filename based on input file name or mapping name
                    if input_file_name:
                        # Use input file name with suffix if multiple mappings
                        if len(mapping_data) > 1:
                            safe_name = self._generate_safe_filename(f"{input_file_name}_{i+1}")
                        else:
                            safe_name = self._generate_safe_filename(input_file_name)
                    else:
                        # Fall back to mapping name
                        safe_name = self._generate_safe_filename(mapping_name)
                    
                    generated_scripts[safe_name] = processed_script
                    
                    self.logger.info(f"Successfully generated script for {mapping_name}")
                else:
                    self.logger.error(f"Failed to generate script for {mapping_name}")
                    
            except Exception as e:
                self.logger.error(f"Error generating script for {mapping_name}: {str(e)}")
                continue
        
        self.logger.info(f"Generated {len(generated_scripts)} SQL scripts")
        return generated_scripts
    
    def _generate_single_script(self, mapping: Dict[str, Any]) -> Optional[str]:
        """Generate a single SQL script from mapping data."""
        
        # Use Ollama to generate the script
        sql_script = self.ollama_client.generate_sql_from_mapping(mapping)
        
        if not sql_script:
            return None
        
        # Clean up the generated script
        sql_script = self._clean_generated_sql(sql_script)
        
        return sql_script
    
    def _clean_generated_sql(self, sql_script: str) -> str:
        """Clean and format generated SQL script."""
        
        # Remove markdown code blocks if present
        sql_script = re.sub(r'```sql\n?', '', sql_script)
        sql_script = re.sub(r'```\n?', '', sql_script)
        
        # Remove extra whitespace
        lines = sql_script.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Skip empty lines at the beginning
            if not cleaned_lines and not line.strip():
                continue
            cleaned_lines.append(line.rstrip())
        
        # Remove trailing empty lines
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        
        return '\n'.join(cleaned_lines)
    
    def _post_process_script(self, sql_script: str, mapping: Dict[str, Any]) -> str:
        """Post-process the generated SQL script."""
        
        # Add header comment if enabled
        if self.include_comments:
            header = self._generate_script_header(mapping)
            sql_script = header + '\n\n' + sql_script
        
        # Apply SQL dialect specific formatting
        if self.sql_dialect != 'standard':
            sql_script = self._apply_dialect_formatting(sql_script)
        
        # Optimize for performance if enabled
        if self.optimize_for_performance:
            sql_script = self._apply_performance_optimizations(sql_script)
        
        # Format based on output format
        if self.output_format == 'view':
            sql_script = self._wrap_as_view(sql_script, mapping)
        elif self.output_format == 'procedure':
            sql_script = self._wrap_as_procedure(sql_script, mapping)
        
        return sql_script
    
    def _generate_script_header(self, mapping: Dict[str, Any]) -> str:
        """Generate a header comment for the SQL script."""
        
        mapping_name = mapping.get('name', 'Unknown')
        target_table = mapping.get('target_table', 'Unknown')
        source_tables = mapping.get('source_tables', [])
        sheet_name = mapping.get('metadata', {}).get('sheet_name', 'Unknown')
        
        header = f"""/*
 * SQL Script Generated by Mapping Tables Automation Tool
 * 
 * Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 * Mapping Name: {mapping_name}
 * Source Sheet: {sheet_name}
 * Target Table: {target_table}
 * Source Tables: {', '.join(source_tables) if source_tables else 'Not specified'}
 * 
 * Description:
 * This script was automatically generated from Excel mapping specifications
 * provided by the BA team. It includes all specified transformations,
 * business rules, and data mappings.
 * 
 * Usage:
 * - Review the generated SQL before executing in production
 * - Ensure all source tables and columns exist
 * - Verify data types and transformations
 * - Test with sample data first
 */"""
        
        return header
    
    def _apply_dialect_formatting(self, sql_script: str) -> str:
        """Apply SQL dialect specific formatting."""
        
        if self.sql_dialect.lower() == 'mysql':
            # MySQL specific formatting
            sql_script = sql_script.replace('ISNULL(', 'IFNULL(')
            
        elif self.sql_dialect.lower() == 'postgresql':
            # PostgreSQL specific formatting
            sql_script = sql_script.replace('ISNULL(', 'COALESCE(')
            
        elif self.sql_dialect.lower() == 'oracle':
            # Oracle specific formatting
            sql_script = sql_script.replace('ISNULL(', 'NVL(')
            
        elif self.sql_dialect.lower() == 'sqlserver':
            # SQL Server specific formatting
            sql_script = sql_script.replace('LIMIT ', 'TOP ')
        
        return sql_script
    
    def _apply_performance_optimizations(self, sql_script: str) -> str:
        """Apply basic performance optimizations."""
        
        # Add hints for common performance issues
        optimizations = []
        
        # Check for SELECT *
        if 'SELECT *' in sql_script.upper():
            optimization = """
-- PERFORMANCE NOTE: Consider replacing SELECT * with specific column names
-- for better performance and maintainability"""
            optimizations.append(optimization)
        
        # Check for functions in WHERE clause
        if re.search(r'WHERE.*\w+\(.*\)', sql_script, re.IGNORECASE):
            optimization = """
-- PERFORMANCE NOTE: Functions in WHERE clause may prevent index usage
-- Consider restructuring conditions when possible"""
            optimizations.append(optimization)
        
        if optimizations:
            performance_header = """
/* PERFORMANCE OPTIMIZATION NOTES:
 * The following suggestions may help improve query performance:
 */""" + '\n'.join(optimizations)
            
            sql_script = performance_header + '\n\n' + sql_script
        
        return sql_script
    
    def _wrap_as_view(self, sql_script: str, mapping: Dict[str, Any]) -> str:
        """Wrap SQL script as a CREATE VIEW statement."""
        
        view_name = mapping.get('target_table', 'generated_view')
        
        # Extract the main SELECT statement
        select_match = re.search(r'(SELECT.*)', sql_script, re.DOTALL | re.IGNORECASE)
        
        if select_match:
            select_statement = select_match.group(1).strip()
            
            view_sql = f"""CREATE OR REPLACE VIEW {view_name} AS
{select_statement};

-- Grant permissions (adjust as needed)
-- GRANT SELECT ON {view_name} TO reporting_users;"""
            
            return view_sql
        
        return sql_script
    
    def _wrap_as_procedure(self, sql_script: str, mapping: Dict[str, Any]) -> str:
        """Wrap SQL script as a stored procedure."""
        
        procedure_name = f"sp_{mapping.get('target_table', 'generated_procedure')}"
        
        procedure_sql = f"""CREATE OR REPLACE PROCEDURE {procedure_name}()
LANGUAGE SQL
AS $$
BEGIN
    -- Generated SQL Script
    {sql_script}
END;
$$;

-- Usage example:
-- CALL {procedure_name}();"""
        
        return procedure_sql
    
    def _generate_safe_filename(self, name: str) -> str:
        """Generate a safe filename from mapping name."""
        
        # Remove or replace invalid characters
        safe_name = re.sub(r'[^\w\-_\.]', '_', name)
        safe_name = re.sub(r'_+', '_', safe_name)  # Replace multiple underscores
        safe_name = safe_name.strip('_')  # Remove leading/trailing underscores
        
        # Ensure it's not empty
        if not safe_name:
            safe_name = 'generated_script'
        
        return safe_name
    
    def generate_summary_report(self, mapping_data: List[Dict[str, Any]], 
                              generated_scripts: Dict[str, str]) -> str:
        """Generate a summary report of the generation process."""
        
        report = f"""# SQL Generation Summary Report

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview
- Total mappings processed: {len(mapping_data)}
- SQL scripts generated: {len(generated_scripts)}
- Success rate: {len(generated_scripts)/len(mapping_data)*100:.1f}%

## Generated Scripts:
"""
        
        for script_name in generated_scripts.keys():
            report += f"- {script_name}.sql\n"
        
        # Add mapping details
        report += "\n## Mapping Details:\n"
        for i, mapping in enumerate(mapping_data, 1):
            name = mapping.get('name', f'Mapping_{i}')
            target = mapping.get('target_table', 'Unknown')
            sources = mapping.get('source_tables', [])
            columns = len(mapping.get('columns', []))
            
            report += f"""
### {i}. {name}
- Target Table: {target}
- Source Tables: {', '.join(sources) if sources else 'Not specified'}
- Column Mappings: {columns}
- Transformations: {len(mapping.get('transformations', []))}
- Business Rules: {len(mapping.get('business_rules', []))}
"""
        
        # Add configuration info
        report += f"""
## Configuration Used:
- SQL Dialect: {self.sql_dialect}
- Output Format: {self.output_format}
- Include Comments: {self.include_comments}
- Validate Syntax: {self.validate_syntax}
- Performance Optimization: {self.optimize_for_performance}

## Next Steps:
1. Review generated SQL scripts in the output directory
2. Validate scripts against your database schema
3. Test with sample data before production deployment
4. Adjust source table and column references as needed
5. Configure appropriate permissions and access controls

## Support:
For issues or questions about the generated scripts, review the mapping
specifications and regenerate if necessary.
"""
        
        return report