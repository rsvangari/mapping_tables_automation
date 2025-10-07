"""
Ollama Client

This module handles communication with Ollama AI models for SQL generation.
It provides methods to generate SQL scripts based on mapping data.
"""

import requests
import json
import logging
from typing import Dict, List, Any, Optional
import time


class OllamaClient:
    """Client for interacting with Ollama AI models."""
    
    def __init__(self, model: str = "llama3.2", config: Dict[str, Any] = None):
        self.model = model
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Default configuration
        self.base_url = self.config.get('base_url', 'http://localhost:11434')
        self.timeout = self.config.get('timeout', 300)  # 5 minutes
        self.max_retries = self.config.get('max_retries', 3)
        self.retry_delay = self.config.get('retry_delay', 2)
        
        # Generation parameters
        self.temperature = self.config.get('temperature', 0.1)
        self.top_p = self.config.get('top_p', 0.9)
        self.max_tokens = self.config.get('max_tokens', 4000)
        
        self.logger.info(f"Initialized Ollama client with model: {self.model}")
    
    def check_model_availability(self) -> bool:
        """Check if the specified model is available in Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                available_models = [model['name'] for model in models]
                
                # Check for exact match or partial match
                model_available = any(
                    self.model in model_name or model_name.startswith(self.model)
                    for model_name in available_models
                )
                
                if not model_available:
                    self.logger.warning(f"Model {self.model} not found. Available models: {available_models}")
                    return False
                
                self.logger.info(f"Model {self.model} is available")
                return True
            else:
                self.logger.error(f"Failed to check model availability: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error connecting to Ollama: {str(e)}")
            return False
    
    def pull_model(self) -> bool:
        """Pull the model if not available."""
        try:
            self.logger.info(f"Pulling model: {self.model}")
            
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": self.model},
                timeout=600  # 10 minutes for model download
            )
            
            if response.status_code == 200:
                self.logger.info(f"Successfully pulled model: {self.model}")
                return True
            else:
                self.logger.error(f"Failed to pull model: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error pulling model: {str(e)}")
            return False
    
    def generate_response(self, prompt: str, system_prompt: str = None) -> Optional[str]:
        """
        Generate response from Ollama model.
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt for context
            
        Returns:
            Generated response or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                # Prepare the request payload
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        "top_p": self.top_p,
                        "num_predict": self.max_tokens
                    }
                }
                
                if system_prompt:
                    payload["system"] = system_prompt
                
                self.logger.debug(f"Sending request to Ollama (attempt {attempt + 1})")
                
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    generated_text = result.get('response', '').strip()
                    
                    if generated_text:
                        self.logger.debug("Successfully generated response")
                        return generated_text
                    else:
                        self.logger.warning("Empty response from Ollama")
                        
                else:
                    self.logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                    
            except requests.exceptions.Timeout:
                self.logger.warning(f"Request timeout (attempt {attempt + 1})")
            except requests.exceptions.RequestException as e:
                self.logger.error(f"Request error (attempt {attempt + 1}): {str(e)}")
            except json.JSONDecodeError as e:
                self.logger.error(f"JSON decode error (attempt {attempt + 1}): {str(e)}")
            
            if attempt < self.max_retries - 1:
                self.logger.info(f"Retrying in {self.retry_delay} seconds...")
                time.sleep(self.retry_delay)
        
        self.logger.error(f"Failed to generate response after {self.max_retries} attempts")
        return None
    
    def generate_sql_from_mapping(self, mapping_data: Dict[str, Any]) -> Optional[str]:
        """
        Generate SQL script from mapping data.
        
        Args:
            mapping_data: Dictionary containing mapping information
            
        Returns:
            Generated SQL script or None if failed
        """
        system_prompt = """You are an expert SQL developer specializing in data transformation and ETL processes. 
Your task is to generate high-quality SQL scripts based on mapping specifications provided by Business Analysts.

CRITICAL: You MUST implement ALL transformation rules from Column D and filter conditions from Column E in the mapping document.

MUST follow this exact structure and format for all SQL scripts:

1. **Initial Comment**: Start with: "-- Create a temporary table to hold the transformed data"
2. **CREATE TEMPORARY TABLE**: Use "CREATE TEMPORARY TABLE transactions" with proper column definitions based on Data Type column
3. **Transformation Comment**: Add: "-- Define the transformation logic"
4. **INSERT INTO SELECT**: Implement ALL transformation rules from "Transformation / Rule" column:
   - For "Direct mapping": Simple column assignment
   - For date conversions: Use appropriate DATE functions
   - For currency conversions: Apply conversion logic
   - For code mappings: Use CASE statements to map codes
   - For default/null handling: Use COALESCE or CASE statements
   - For joins: Include proper JOIN syntax with referenced tables
   - For aggregations: Apply SUM, COUNT, AVG etc. as specified
   - For calculations: Implement mathematical operations
5. **WHERE Clause**: Implement ALL filter conditions from "Filter / Condition" column:
   - Apply NOT NULL filters where specified
   - Add date range filters
   - Include value validation filters
   - Apply IN/NOT IN conditions
   - Skip "Optional" filters
6. **FROM Clause**: Use FROM with placeholder: "your_source_table" 
7. **Index Creation**: Create index on date column
8. **Error Handling**: Include BEGIN TRY / BEGIN CATCH

TRANSFORMATION IMPLEMENTATION RULES:
- "Direct mapping" = Simple assignment (source_col AS target_col)
- "Convert from string to DATE" = DATE(source_col) or CAST(source_col AS DATE)
- "Apply currency conversion" = source_col * exchange_rate or CASE for currency logic
- "Map codes" = CASE WHEN source_col = 'CR' THEN 'Credit' WHEN source_col = 'DR' THEN 'Debit' END
- "Default to X if null" = COALESCE(source_col, 'X')
- "JOIN table" = Include proper JOIN syntax
- Mathematical expressions = Implement calculations exactly as specified

FILTER IMPLEMENTATION RULES:
- "Not Null" = source_col IS NOT NULL
- Date comparisons = source_col >= 'date' or source_col BETWEEN 'date1' AND 'date2'
- Value comparisons = source_col > 0, source_col < 100, etc.
- IN conditions = source_col IN ('val1', 'val2')
- "Optional" = Do NOT add filter (skip this condition)

You MUST analyze each row in the mapping and implement the exact transformation and filter logic specified.

Example format to follow exactly:
-- Create a temporary table to hold the transformed data
CREATE TEMPORARY TABLE transactions (
    transaction_id INTEGER,
    transaction_date DATE,
    amount DECIMAL(12,2),
    transaction_type VARCHAR(20),
    created_user VARCHAR(50)
);

-- Define the transformation logic
INSERT INTO transactions (transaction_id, transaction_date, amount, transaction_type, created_user)
SELECT 
    txn_id AS transaction_id, -- Direct mapping
    DATE(txn_date) AS transaction_date, -- Convert from string to DATE format
    CAST(txn_amount AS DECIMAL(12,2)) AS amount, -- Apply transformation logic
    CASE WHEN txn_type = 'CR' THEN 'Credit' WHEN txn_type = 'DR' THEN 'Debit' END AS transaction_type, -- Map codes
    COALESCE(created_by, 'SYSTEM') AS created_user  -- Default to 'SYSTEM' if null
FROM 
    your_source_table t
    LEFT JOIN customers c ON t.customer_id = c.customer_id
    LEFT JOIN products p ON t.product_id = p.product_id
    LEFT JOIN locations l ON t.location_id = l.location_id
    LEFT JOIN merchants m ON t.merchant_id = m.merchant_id
    LEFT JOIN payment_methods pm ON t.payment_method_id = pm.payment_method_id
WHERE 
    t.txn_id IS NOT NULL  -- Filter: Not Null
    AND t.txn_date >= '2020-01-01'  -- Filter: Date range
    AND t.txn_amount > 0  -- Filter: Amount validation
    AND t.txn_type IN ('CR','DR');  -- Filter: Valid codes only
    -- Skip 'Optional' filters

-- Create an index on the transaction_date column for performance optimization
CREATE INDEX idx_transaction_date ON transactions (transaction_date);

BEGIN TRY
    -- Perform any additional transformations or calculations as needed
END TRY
BEGIN CATCH
    -- Handle and log any errors that occur during execution
    DECLARE @ErrorMessage NVARCHAR(4000);
    SET @ErrorMessage = ERROR_MESSAGE();
    RAISERROR (@ErrorMessage, 16, 1);
END CATCH;"""
        
        # Create detailed prompt from mapping data
        prompt = self._create_sql_generation_prompt(mapping_data)
        
        self.logger.info(f"Generating SQL for mapping: {mapping_data.get('name', 'Unknown')}")
        
        return self.generate_response(prompt, system_prompt)
    
    def _create_sql_generation_prompt(self, mapping_data: Dict[str, Any]) -> str:
        """Create detailed prompt for SQL generation."""
        
        mapping_name = mapping_data.get('name', 'Unknown Mapping')
        source_tables = mapping_data.get('source_tables', [])
        target_table = mapping_data.get('target_table', 'target _table')
        columns = mapping_data.get('columns', [])
        transformations = mapping_data.get('transformations', [])
        business_rules = mapping_data.get('business_rules', [])
        joins = mapping_data.get('joins', [])
        filters = mapping_data.get('filters', [])
        
        prompt = f"""Generate a SQL script based on the following mapping specification:

**Mapping Name:** {mapping_name}

**Source Tables:**
{chr(10).join([f"- {table}" for table in source_tables]) if source_tables else "- Not specified"}

**Target Table:** {target_table}

**Column Mappings with Source Tables:**"""
        
        if columns:
            for i, col in enumerate(columns, 1):
                source_column = col.get('source_column', 'N/A')
                target_column = col.get('target_column', 'N/A')
                data_type = col.get('data_type', 'N/A')
                transformation = col.get('transformation', 'Direct mapping')
                
                prompt += f"""
{i}. Source: {source_column} → Target: {target_column}"""
                prompt += f"\n   Data Type: {data_type}"
                prompt += f"\n   Transformation Rule: {transformation}"
        else:
            prompt += "\n- No specific column mappings provided"
        
        if transformations:
            prompt += f"""

**Transformations:**
{chr(10).join([f"- {t.get('details', str(t))}" for t in transformations])}"""
        
        if business_rules:
            prompt += f"""

**Business Rules:**
{chr(10).join([f"- {rule}" for rule in business_rules])}"""
        
        if joins:
            prompt += f"""

**Join Conditions:**
{chr(10).join([f"- {join}" for join in joins])}"""
        
        if filters:
            prompt += f"""

**Filter Conditions (MUST implement in WHERE clause):**
{chr(10).join([f"- {filter_cond}" for filter_cond in filters])}"""
        
        prompt += """

**Requirements:**
1. MANDATORY: Implement ALL transformation rules from "Transformation / Rule" column (Column D)
2. MANDATORY: Apply ALL filter conditions from "Filter / Condition" column (Column E) in WHERE clause
3. Create SQL script with this structure:
   a. CREATE TEMPORARY TABLE with exact data types from mapping
   b. INSERT INTO SELECT with complete transformation logic
   c. WHERE clause implementing all filter conditions
   d. Proper JOIN syntax if transformations reference other tables
   e. Error handling with BEGIN TRY/BEGIN CATCH blocks
4. For each column mapping, you MUST:
   - Read the transformation rule from Column D and implement it exactly
   - Read the filter condition from Column E and add it to WHERE clause
   - Use the exact data type from Column C
5. Common transformation patterns to implement:
   - Code mappings: Use CASE statements
   - Date conversions: Use DATE() or CAST functions
   - Default values: Use COALESCE() 
   - Currency conversions: Apply conversion logic
   - Mathematical calculations: Implement exact formulas
6. Filter conditions must be combined with AND in WHERE clause
7. Skip filters marked as "Optional"
"""
        return prompt
    
    def validate_sql_syntax(self, sql_script: str) -> Dict[str, Any]:
        system_prompt = (
            "You are a SQL syntax validator. Review the provided SQL script and identify any syntax errors, potential issues, or improvements. "
            "\n\nCheck for:\n"
            "1. Syntax errors\n"
            "2. Missing semicolons\n"
            "3. Incorrect table/column references\n"
            "4. JOIN syntax issues\n"
            "5. Data type compatibility\n"
            "6. Performance concerns\n"
            "\nRespond with JSON only."
        )
        prompt = f"Please validate the following SQL script:\n\n```sql\n{sql_script}\n```\n"
        response = self.generate_response(prompt, system_prompt)
        if response:
            try:
                validation_result = json.loads(response)
                return validation_result
            except Exception:
                self.logger.warning("Could not parse validation response as JSON")
                return {
                    "is_valid": False,
                    "errors": ["Could not validate SQL syntax"],
                    "warnings": [],
                    "suggestions": []
                }
        return {
            "is_valid": False,
            "errors": ["Validation service unavailable"],
            "warnings": [],
            "suggestions": []
        }