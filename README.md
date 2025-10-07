# Mapping Tables Automation Tool

An intelligent automation tool that generates SQL scripts from Excel mapping documents using AI (Ollama models). This tool bridges the gap between Business Analysts and Data Engineers by automatically converting mapping specifications into production-ready SQL code.

## 🎯 Purpose

- **Business Analysts** provide mapping Excel documents with table relationships and transformations
- **Data Engineers** receive auto-generated SQL scripts for dashboard/reporting purposes  
- **AI-Powered** using Ollama models for intelligent SQL generation

## 🚀 Features

- **Excel Parsing**: Flexible parsing of mapping documents with automatic column detection
- **AI Integration**: Uses Ollama models (llama3.2, etc.) for intelligent SQL generation
- **Transformation Support**: Handles complex data transformations and business rules
- **Multiple Output Formats**: Generate SQL scripts, views, or stored procedures
- **SQL Dialect Support**: Standard SQL, MySQL, PostgreSQL, Oracle, SQL Server
- **Validation**: Built-in SQL syntax validation and optimization suggestions
- **Logging**: Comprehensive logging for debugging and audit trails

## 📋 Prerequisites

1. **Python 3.8+** installed
2. **Ollama** installed and running locally
3. **Required Python packages** (see requirements.txt)

### Installing Ollama

Visit [ollama.ai](https://ollama.ai) and install Ollama for your operating system.

After installation, pull a model:
```bash
ollama pull llama3.2
```

Start Ollama service:
```bash
ollama serve
```

## 🛠️ Installation

1. **Clone or download** this repository
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Verify Ollama** is running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

## 📖 Usage

### Basic Usage

```bash
python main.py path/to/mapping_document.xlsx
```

### Advanced Usage

```bash
# Specify output directory
python main.py mapping.xlsx -o /path/to/output

# Use specific Ollama model
python main.py mapping.xlsx -m llama3.2

# Process specific Excel sheet
python main.py mapping.xlsx --sheet "Table Mappings"

# Use custom configuration
python main.py mapping.xlsx -c config/custom_config.yaml

# Enable verbose logging
python main.py mapping.xlsx -v
```

### Command Line Options

- `-o, --output`: Output directory for generated SQL scripts (default: output)
- `-c, --config`: Configuration file path (default: config/config.yaml)
- `-m, --model`: Ollama model to use (default: llama3.2)
- `-v, --verbose`: Enable verbose logging
- `--sheet`: Specific Excel sheet to process (processes all if not specified)

## 📊 Excel Mapping Format

Your Excel mapping document should contain the following columns (flexible naming):

### Required Columns
- **Source Table**: Name of the source table
- **Target Table**: Name of the target/destination table
- **Source Column**: Source column name
- **Target Column**: Target column name

### Optional Columns
- **Data Type**: Target column data type
- **Transformation**: Business logic or transformation rules
- **Business Rule**: Validation or business rules
- **Join Condition**: How tables should be joined
- **Filter Condition**: WHERE clause conditions

### Example Excel Structure

| Source Table | Target Table | Source Column | Target Column | Data Type | Transformation |
|--------------|--------------|---------------|---------------|-----------|----------------|
| customers    | dim_customer | customer_id   | customer_key  | INT       | PRIMARY KEY     |
| customers    | dim_customer | first_name    | full_name     | VARCHAR   | CONCAT(first_name, ' ', last_name) |
| orders       | fact_sales   | order_date    | date_key      | DATE      | DATE_FORMAT    |

## ⚙️ Configuration

Edit `config/config.yaml` to customize the tool:

```yaml
# Ollama settings
ollama:
  base_url: "http://localhost:11434"
  timeout: 300
  temperature: 0.1

# SQL generation settings
sql_generation:
  sql_dialect: "standard"  # mysql, postgresql, oracle, sqlserver
  output_format: "sql"     # sql, view, procedure
  include_comments: true
  validate_syntax: true
```

## 📁 Project Structure

```
mapping_tables_automation/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── config/
│   └── config.yaml        # Configuration file
├── src/
│   ├── parsers/           # Excel parsing modules
│   ├── ai/                # Ollama integration
│   ├── generators/        # SQL generation
│   └── utils/             # Utilities and helpers
├── examples/              # Sample files
├── output/                # Generated SQL scripts
└── logs/                  # Application logs
```

## 🔧 How It Works

1. **Parse Excel**: Reads mapping Excel document and extracts table relationships
2. **Process Mappings**: Identifies source tables, target tables, and transformations
3. **Generate Prompts**: Creates detailed prompts for AI model based on mapping data
4. **AI Generation**: Uses Ollama to generate SQL scripts with transformations
5. **Post-Process**: Cleans, validates, and formats the generated SQL
6. **Output**: Saves production-ready SQL scripts to output directory

## 📝 Generated SQL Features

- **Comprehensive Comments**: Detailed headers with mapping information
- **Error Handling**: Includes appropriate error checking
- **Performance Optimization**: Suggestions for query optimization
- **Multiple Formats**: 
  - Standard SQL scripts
  - CREATE VIEW statements
  - Stored procedures
- **Dialect Support**: Adapts syntax for different database systems

## 🔍 Example Output

```sql
/*
 * SQL Script Generated by Mapping Tables Automation Tool
 * 
 * Generated On: 2024-01-15 10:30:00
 * Mapping Name: Customer_Dimension
 * Target Table: dim_customer
 * Source Tables: customers, addresses
 */

INSERT INTO dim_customer (
    customer_key,
    full_name,
    email,
    address,
    created_date
)
SELECT 
    c.customer_id as customer_key,
    CONCAT(c.first_name, ' ', c.last_name) as full_name,
    c.email,
    CONCAT(a.street, ', ', a.city, ', ', a.state) as address,
    c.created_date
FROM customers c
LEFT JOIN addresses a ON c.customer_id = a.customer_id
WHERE c.status = 'ACTIVE';
```

## 🚨 Troubleshooting

### Common Issues

1. **Ollama not responding**
   - Ensure Ollama is running: `ollama serve`
   - Check the service: `curl http://localhost:11434/api/tags`

2. **Model not found**
   - Pull the model: `ollama pull llama3.2`
   - Use `-m` parameter to specify different model

3. **Excel parsing errors**
   - Verify Excel file format (xlsx, xls)
   - Check column headers match expected patterns
   - Use `-v` for verbose logging

4. **Python package errors**
   - Install requirements: `pip install -r requirements.txt`
   - Update packages: `pip install --upgrade -r requirements.txt`

### Logging

Logs are saved to `logs/` directory with detailed information about:
- Excel parsing progress
- Ollama API interactions
- SQL generation steps
- Validation results

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai) for providing the AI model infrastructure
- [pandas](https://pandas.pydata.org/) for Excel parsing capabilities
- The open-source community for inspiration and tools

---

**Need Help?** 
- Check the `examples/` directory for sample files
- Review logs in `logs/` directory for debugging
- Adjust configuration in `config/config.yaml`