#!/usr/bin/env python3
"""
Main entry point for the Mapping Tables Automation Tool.

This script orchestrates the entire process:
1. Parse Excel mapping documents
2. Use Ollama AI to generate SQL scripts
3. Apply transformations based on mapping requirements
4. Output dashboard/reporting SQL scripts
"""

import argparse
import logging
import sys
import os
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.parsers.excel_parser import ExcelMappingParser
from src.ai.ollama_client import OllamaClient
from src.generators.sql_generator import SQLGenerator
from src.utils.logger import setup_logger
from src.utils.config_manager import ConfigManager


def main():
    """Main function to run the automation tool."""
    parser = argparse.ArgumentParser(
        description="Automate SQL script generation from Excel mapping documents"
    )
    
    parser.add_argument(
        "input_file",
        help="Path to the Excel mapping document"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="output",
        help="Output directory for generated SQL scripts (default: output)"
    )
    
    parser.add_argument(
        "-c", "--config",
        default="config/config.yaml",
        help="Path to configuration file (default: config/config.yaml)"
    )
    
    parser.add_argument(
        "-m", "--model",
        default="llama3.2",
        help="Ollama model to use (default: llama3.2)"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--sheet",
        help="Specific Excel sheet name to process (processes all sheets if not specified)"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logger = setup_logger(log_level)
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config_manager = ConfigManager(args.config)
        config = config_manager.load_config()
        
        # Validate input file
        input_path = Path(args.input_file)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {args.input_file}")
        
        # Create output directory
        output_path = Path(args.output)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Processing mapping document: {input_path}")
        
        # Initialize components
        excel_parser = ExcelMappingParser(config.get('excel', {}))
        ollama_client = OllamaClient(
            model=args.model,
            config=config.get('ollama', {})
        )
        sql_generator = SQLGenerator(
            ollama_client=ollama_client,
            config=config.get('sql_generation', {})
        )
        
        # Parse Excel mapping document
        logger.info("Parsing Excel mapping document...")
        mapping_data = excel_parser.parse(input_path, sheet_name=args.sheet)
        
        if not mapping_data:
            logger.error("No mapping data found in the Excel file")
            sys.exit(1)
        
        # Generate SQL scripts
        logger.info("Generating SQL scripts using Ollama AI...")
        # Pass the input file name for generating output file names
        input_file_stem = input_path.stem  # Get filename without extension
        generated_scripts = sql_generator.generate_scripts(mapping_data, input_file_name=input_file_stem)
        
        # Save generated scripts
        logger.info(f"Saving generated scripts to: {output_path}")
        for script_name, script_content in generated_scripts.items():
            script_file = output_path / f"{script_name}.sql"
            with open(script_file, 'w', encoding='utf-8') as f:
                f.write(script_content)
            logger.info(f"Generated: {script_file}")
        
        logger.info("SQL script generation completed successfully!")
        logger.info(f"Total scripts generated: {len(generated_scripts)}")
        
    except Exception as e:
        logger.error(f"Error during processing: {str(e)}")
        if args.verbose:
            logger.exception("Full error traceback:")
        sys.exit(1)


if __name__ == "__main__":
    main()