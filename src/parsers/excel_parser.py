"""
Excel Mapping Parser

This module handles parsing of Excel mapping documents provided by BA teams.
It extracts table mappings, transformations, and column specifications.
"""

import pandas as pd
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path


class MappingTable:
    """Represents a mapping table with source and target information."""
    
    def __init__(self, name: str):
        self.name = name
        self.source_tables = []
        self.target_table = None
        self.columns = []
        self.transformations = []
        self.business_rules = []
        self.joins = []
        self.filters = []
        self.metadata = {}
    
    def add_column_mapping(self, source_column: str, target_column: str, 
                          data_type: str = None, transformation: str = None):
        """Add a column mapping."""
        self.columns.append({
            'source_column': source_column,
            'target_column': target_column,
            'data_type': data_type,
            'transformation': transformation
        })
    
    def add_transformation(self, transformation_type: str, details: str):
        """Add a transformation rule."""
        self.transformations.append({
            'type': transformation_type,
            'details': details
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert mapping table to dictionary."""
        return {
            'name': self.name,
            'source_tables': self.source_tables,
            'target_table': self.target_table,
            'columns': self.columns,
            'transformations': self.transformations,
            'business_rules': self.business_rules,
            'joins': self.joins,
            'filters': self.filters,
            'metadata': self.metadata
        }


class ExcelMappingParser:
    """Parser for Excel mapping documents."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default column mappings for common headers
        self.column_mappings = {
            'source_table': ['source_table', 'source table', 'from_table', 'source'],
            'target_table': ['target_table', 'target table', 'to_table', 'target'],
            'source_column': ['source_column', 'source column', 'from_column', 'source_field', 'source column'],
            'target_column': ['target_column', 'target column', 'to_column', 'target_field', 'target column'],
            'data_type': ['data_type', 'datatype', 'type', 'data type'],
            'transformation': ['transformation', 'transform', 'logic', 'business_logic', 'transformation / rule', 'transformation rule'],
            'business_rule': ['business_rule', 'business rule', 'rule', 'validation'],
            'join_condition': ['join_condition', 'join condition', 'join', 'relationship'],
            'filter_condition': ['filter_condition', 'filter condition', 'filter', 'where', 'filter / condition']
        }
        
        # Update with config overrides
        if 'column_mappings' in self.config:
            self.column_mappings.update(self.config['column_mappings'])
    
    def _find_header_column(self, df: pd.DataFrame, header_type: str) -> Optional[str]:
        """Find the actual column name for a header type."""
        possible_names = self.column_mappings.get(header_type, [])
        df_columns_lower = [col.lower().strip() for col in df.columns]
        
        for possible_name in possible_names:
            if possible_name.lower() in df_columns_lower:
                # Return the actual column name from the DataFrame
                idx = df_columns_lower.index(possible_name.lower())
                return df.columns[idx]
        
        return None
    
    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and prepare DataFrame for processing."""
        # Remove completely empty rows and columns
        df = df.dropna(how='all').dropna(axis=1, how='all')
        
        # Strip whitespace from string columns
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.strip()
                df[col] = df[col].replace('nan', None)
        
        return df
    
    def _parse_mapping_sheet(self, df: pd.DataFrame, sheet_name: str) -> List[MappingTable]:
        """Parse a single sheet into mapping tables."""
        self.logger.info(f"Parsing sheet: {sheet_name}")
        
        df = self._clean_dataframe(df)
        
        if df.empty:
            self.logger.warning(f"Sheet {sheet_name} is empty")
            return []
        
        # Find relevant columns
        source_table_col = self._find_header_column(df, 'source_table')
        target_table_col = self._find_header_column(df, 'target_table')
        source_column_col = self._find_header_column(df, 'source_column')
        target_column_col = self._find_header_column(df, 'target_column')
        data_type_col = self._find_header_column(df, 'data_type')
        transformation_col = self._find_header_column(df, 'transformation')
        business_rule_col = self._find_header_column(df, 'business_rule')
        join_condition_col = self._find_header_column(df, 'join_condition')
        filter_condition_col = self._find_header_column(df, 'filter_condition')
        
        self.logger.debug(f"Found columns - Source Table: {source_table_col}, "
                         f"Target Table: {target_table_col}, "
                         f"Source Column: {source_column_col}, "
                         f"Target Column: {target_column_col}")
        
        # Group by target table to create mapping tables
        mapping_tables = []
        
        if target_table_col and target_table_col in df.columns:
            # Group by target table
            for target_table, group in df.groupby(target_table_col):
                if pd.isna(target_table) or target_table in ['None', '']:
                    continue
                
                mapping_table = MappingTable(f"{sheet_name}_{target_table}")
                mapping_table.target_table = target_table
                mapping_table.metadata['sheet_name'] = sheet_name
                
                # Process each row in the group
                for _, row in group.iterrows():
                    # Add source tables
                    if source_table_col and not pd.isna(row.get(source_table_col)):
                        source_table = row[source_table_col]
                        if source_table not in mapping_table.source_tables:
                            mapping_table.source_tables.append(source_table)
                    
                    # Add column mappings
                    if source_column_col and target_column_col:
                        source_col = row.get(source_column_col)
                        target_col = row.get(target_column_col)
                        
                        if not pd.isna(source_col) and not pd.isna(target_col):
                            data_type = row.get(data_type_col) if data_type_col else None
                            transformation = row.get(transformation_col) if transformation_col else None
                            
                            mapping_table.add_column_mapping(
                                source_column=source_col,
                                target_column=target_col,
                                data_type=data_type,
                                transformation=transformation
                            )
                    
                    # Add transformations
                    if transformation_col and not pd.isna(row.get(transformation_col)):
                        mapping_table.add_transformation(
                            transformation_type="column_transformation",
                            details=row[transformation_col]
                        )
                    
                    # Add business rules
                    if business_rule_col and not pd.isna(row.get(business_rule_col)):
                        mapping_table.business_rules.append(row[business_rule_col])
                    
                    # Add join conditions
                    if join_condition_col and not pd.isna(row.get(join_condition_col)):
                        mapping_table.joins.append(row[join_condition_col])
                    
                    # Add filter conditions
                    if filter_condition_col and not pd.isna(row.get(filter_condition_col)):
                        mapping_table.filters.append(row[filter_condition_col])
                
                if mapping_table.columns or mapping_table.transformations:
                    mapping_tables.append(mapping_table)
        
        else:
            # If no target table column, create a single mapping table for the sheet
            mapping_table = MappingTable(sheet_name)
            mapping_table.metadata['sheet_name'] = sheet_name
            
            # Process all rows
            for _, row in df.iterrows():
                # Extract source tables
                if source_table_col and not pd.isna(row.get(source_table_col)):
                    source_table = row[source_table_col]
                    if source_table not in mapping_table.source_tables:
                        mapping_table.source_tables.append(source_table)
                
                # Add column mappings if available
                if source_column_col and target_column_col:
                    source_col = row.get(source_column_col)
                    target_col = row.get(target_column_col)
                    
                    if not pd.isna(source_col) and not pd.isna(target_col):
                        data_type = row.get(data_type_col) if data_type_col else None
                        transformation = row.get(transformation_col) if transformation_col else None
                        
                        mapping_table.add_column_mapping(
                            source_column=source_col,
                            target_column=target_col,
                            data_type=data_type,
                            transformation=transformation
                        )
            
            if mapping_table.columns or mapping_table.source_tables:
                mapping_tables.append(mapping_table)
        
        self.logger.info(f"Parsed {len(mapping_tables)} mapping tables from sheet {sheet_name}")
        return mapping_tables
    
    def parse(self, file_path: Path, sheet_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Parse Excel mapping document.
        
        Args:
            file_path: Path to the Excel file
            sheet_name: Optional specific sheet name to process
            
        Returns:
            List of mapping table dictionaries
        """
        self.logger.info(f"Starting to parse Excel file: {file_path}")
        
        try:
            # Read Excel file
            if sheet_name:
                # Read specific sheet
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                mapping_tables = self._parse_mapping_sheet(df, sheet_name)
            else:
                # Read all sheets
                excel_file = pd.ExcelFile(file_path)
                mapping_tables = []
                
                for sheet in excel_file.sheet_names:
                    self.logger.info(f"Processing sheet: {sheet}")
                    try:
                        df = pd.read_excel(file_path, sheet_name=sheet)
                        sheet_mappings = self._parse_mapping_sheet(df, sheet)
                        mapping_tables.extend(sheet_mappings)
                    except Exception as e:
                        self.logger.error(f"Error processing sheet {sheet}: {str(e)}")
                        continue
            
            # Convert to dictionaries
            result = [mapping.to_dict() for mapping in mapping_tables]
            
            self.logger.info(f"Successfully parsed {len(result)} mapping tables")
            return result
            
        except Exception as e:
            self.logger.error(f"Error parsing Excel file: {str(e)}")
            raise
    
    def validate_mapping(self, mapping_data: List[Dict[str, Any]]) -> List[str]:
        """
        Validate parsed mapping data and return list of issues.
        
        Args:
            mapping_data: List of mapping dictionaries
            
        Returns:
            List of validation issues
        """
        issues = []
        
        for i, mapping in enumerate(mapping_data):
            mapping_name = mapping.get('name', f'Mapping_{i}')
            
            # Check if mapping has source tables
            if not mapping.get('source_tables'):
                issues.append(f"{mapping_name}: No source tables defined")
            
            # Check if mapping has columns
            if not mapping.get('columns'):
                issues.append(f"{mapping_name}: No column mappings defined")
            
            # Check for empty target table
            if not mapping.get('target_table'):
                issues.append(f"{mapping_name}: No target table defined")
            
            # Validate column mappings
            for j, column in enumerate(mapping.get('columns', [])):
                if not column.get('source_column'):
                    issues.append(f"{mapping_name}, Column {j}: Missing source column")
                if not column.get('target_column'):
                    issues.append(f"{mapping_name}, Column {j}: Missing target column")
        
        return issues