# Usage Examples for Mapping Tables Automation Tool

This document provides detailed examples of how to use the Mapping Tables Automation Tool with different scenarios.

## Quick Start Example

### 1. Basic Usage

```bash
python main.py examples/sample_mapping_document.xlsx
```

This will:
- Parse the sample Excel file
- Generate SQL scripts using the default llama3.2 model
- Save results to the `output/` directory

### 2. With Custom Output Directory

```bash
python main.py examples/sample_mapping_document.xlsx -o /path/to/custom/output
```

### 3. Specific Excel Sheet

```bash
python main.py examples/sample_mapping_document.xlsx --sheet "Customer Dimension"
```

## Advanced Examples

### 1. Different AI Models

```bash
# Use a different Ollama model
python main.py mapping.xlsx -m codellama

# Use a specific model version
python main.py mapping.xlsx -m llama3.2:7b
```

### 2. Custom Configuration

Create a custom config file `my_config.yaml`:

```yaml
sql_generation:
  sql_dialect: "mysql"
  output_format: "view"
  include_comments: true

ollama:
  temperature: 0.2
  max_tokens: 8000
```

Then use it:

```bash
python main.py mapping.xlsx -c my_config.yaml
```

### 3. Batch Processing

Process multiple files:

```bash
#!/bin/bash
for file in mappings/*.xlsx; do
    echo "Processing $file..."
    python main.py "$file" -o "output/$(basename "$file" .xlsx)"
done
```

## Excel Mapping Examples

### Example 1: Simple Table Mapping

| Source Table | Target Table | Source Column | Target Column | Data Type | Transformation |
|--------------|--------------|---------------|---------------|-----------|----------------|
| users        | dim_user     | id            | user_key      | INT       | PRIMARY KEY    |
| users        | dim_user     | email         | email         | VARCHAR   | LOWER(email)   |
| users        | dim_user     | created_at    | created_date  | DATE      | DATE(created_at) |

**Generated SQL:**
```sql
INSERT INTO dim_user (user_key, email, created_date)
SELECT 
    u.id as user_key,
    LOWER(u.email) as email,
    DATE(u.created_at) as created_date
FROM users u
WHERE u.email IS NOT NULL;
```

### Example 2: Complex Join with Aggregation

| Source Table | Target Table | Source Column | Target Column | Data Type | Transformation | Join Condition |
|--------------|--------------|---------------|---------------|-----------|----------------|----------------|
| orders       | fact_sales   | order_id      | order_key     | BIGINT    | Direct         |                |
| order_items  | fact_sales   | quantity      | total_qty     | INT       | SUM(quantity)  | orders.order_id = order_items.order_id |
| order_items  | fact_sales   | price         | total_amount  | DECIMAL   | SUM(quantity * price) | orders.order_id = order_items.order_id |

**Generated SQL:**
```sql
INSERT INTO fact_sales (order_key, total_qty, total_amount)
SELECT 
    o.order_id as order_key,
    SUM(oi.quantity) as total_qty,
    SUM(oi.quantity * oi.price) as total_amount
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id;
```

### Example 3: Data Quality Rules

| Source Table | Target Column | Business Rule | Filter Condition |
|--------------|---------------|---------------|------------------|
| customers    | email         | Must be valid email | email LIKE '%@%' |
| customers    | phone         | Clean phone format | phone IS NOT NULL |
| customers    | status        | Active customers only | status = 'ACTIVE' |

## Output Formats

### 1. Standard SQL (default)

```bash
python main.py mapping.xlsx
```

Generates executable SQL scripts.

### 2. Views

```bash
python main.py mapping.xlsx -c config_views.yaml
```

Where `config_views.yaml` contains:
```yaml
sql_generation:
  output_format: "view"
```

Generates:
```sql
CREATE OR REPLACE VIEW dim_customer AS
SELECT 
    customer_id as customer_key,
    CONCAT(first_name, ' ', last_name) as full_name,
    email
FROM customers
WHERE status = 'ACTIVE';
```

### 3. Stored Procedures

```yaml
sql_generation:
  output_format: "procedure"
```

Generates:
```sql
CREATE OR REPLACE PROCEDURE sp_dim_customer()
LANGUAGE SQL
AS $$
BEGIN
    INSERT INTO dim_customer...
END;
$$;
```

## Database-Specific Examples

### MySQL

```yaml
sql_generation:
  sql_dialect: "mysql"
```

Generated features:
- Uses `IFNULL()` instead of `COALESCE()`
- MySQL-specific date functions
- Appropriate data type mappings

### PostgreSQL

```yaml
sql_generation:
  sql_dialect: "postgresql"
```

Generated features:
- Uses `COALESCE()` for null handling
- PostgreSQL array functions
- Proper casting syntax

### SQL Server

```yaml
sql_generation:
  sql_dialect: "sqlserver"
```

Generated features:
- Uses `TOP` instead of `LIMIT`
- SQL Server specific functions
- Proper bracket notation for identifiers

## Error Handling Examples

### 1. Excel File Issues

```bash
python main.py nonexistent.xlsx
# Output: Error: Input file not found: nonexistent.xlsx
```

### 2. Ollama Connection Issues

```bash
python main.py mapping.xlsx
# Output: Error connecting to Ollama: Connection refused
# Solution: Start Ollama with 'ollama serve'
```

### 3. Invalid Configuration

```bash
python main.py mapping.xlsx -c invalid_config.yaml
# Output: Error loading configuration: Invalid SQL dialect
```

## Performance Tips

### 1. Large Excel Files

For large Excel files, process specific sheets:

```bash
python main.py large_mapping.xlsx --sheet "Priority_Tables"
```

### 2. Batch Processing with Parallel Jobs

```bash
#!/bin/bash
for sheet in "Dimension_Tables" "Fact_Tables" "Staging_Tables"; do
    python main.py mapping.xlsx --sheet "$sheet" -o "output/$sheet" &
done
wait
```

### 3. Optimized AI Settings

For faster generation with slightly less precision:

```yaml
ollama:
  temperature: 0.3
  max_tokens: 2000
  timeout: 120
```

## Validation Examples

### 1. Check Generated SQL

```bash
python main.py mapping.xlsx -v
```

The verbose output will show:
- Parsing progress
- AI generation steps
- SQL validation results

### 2. Manual Validation

```sql
-- Always review generated SQL before production use
-- Check table names, column names, and join conditions
-- Verify data type conversions
-- Test with sample data first
```

## Integration Examples

### 1. CI/CD Pipeline

```yaml
# .github/workflows/sql-generation.yml
name: Generate SQL Scripts
on:
  push:
    paths: ['mappings/*.xlsx']

jobs:
  generate-sql:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Generate SQL
        run: |
          for file in mappings/*.xlsx; do
            python main.py "$file" -o generated-sql/
          done
      - name: Commit generated SQL
        run: |
          git add generated-sql/
          git commit -m "Auto-generated SQL scripts"
          git push
```

### 2. Data Pipeline Integration

```python
# pipeline.py
import subprocess
import os

def generate_sql_from_mappings(mapping_files):
    for mapping_file in mapping_files:
        cmd = [
            'python', 'main.py', 
            mapping_file,
            '-o', 'pipeline/sql',
            '-c', 'pipeline/config.yaml'
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"SQL generation failed: {result.stderr}")
        
        print(f"Generated SQL for {mapping_file}")

# Usage
mappings = ['mappings/customers.xlsx', 'mappings/orders.xlsx']
generate_sql_from_mappings(mappings)
```

## Troubleshooting Common Issues

### Issue 1: Column Not Found

**Error:** "Column 'source_table' not found"

**Solution:** Check column header names in Excel. Use flexible naming:
- "source_table", "Source Table", "from_table", etc.

### Issue 2: Empty Output

**Error:** No SQL scripts generated

**Solution:** 
1. Check Excel file has data
2. Verify column mappings in config
3. Use `-v` for verbose logging

### Issue 3: Ollama Timeout

**Error:** Request timeout

**Solution:**
```yaml
ollama:
  timeout: 600  # Increase timeout to 10 minutes
```

### Issue 4: Invalid SQL Generated

**Solution:**
1. Review Excel mapping data
2. Add more specific transformation rules
3. Use business rules column for additional context

---

For more examples and use cases, check the `examples/` directory in the project repository.