"""
Sample Excel Mapping Generator

This script creates a sample Excel mapping document that demonstrates
the expected format for the automation tool.
"""

import pandas as pd
from pathlib import Path


def create_sample_mapping():
    """Create a sample Excel mapping document."""
    
    # Sample data for customer dimension mapping
    customer_mapping = [
        {
            'Source Table': 'customers',
            'Target Table': 'dim_customer',
            'Source Column': 'customer_id',
            'Target Column': 'customer_key',
            'Data Type': 'INT',
            'Transformation': 'PRIMARY KEY - Direct mapping',
            'Business Rule': 'Must be unique and not null',
            'Join Condition': '',
            'Filter Condition': ''
        },
        {
            'Source Table': 'customers',
            'Target Table': 'dim_customer',
            'Source Column': 'first_name',
            'Target Column': 'full_name',
            'Data Type': 'VARCHAR(100)',
            'Transformation': "CONCAT(first_name, ' ', last_name)",
            'Business Rule': 'Combine first and last name',
            'Join Condition': '',
            'Filter Condition': ''
        },
        {
            'Source Table': 'customers',
            'Target Table': 'dim_customer',
            'Source Column': 'last_name',
            'Target Column': 'full_name',
            'Data Type': 'VARCHAR(100)',
            'Transformation': "CONCAT(first_name, ' ', last_name)",
            'Business Rule': 'Combine first and last name',
            'Join Condition': '',
            'Filter Condition': ''
        },
        {
            'Source Table': 'customers',
            'Target Table': 'dim_customer',
            'Source Column': 'email',
            'Target Column': 'email',
            'Data Type': 'VARCHAR(255)',
            'Transformation': 'LOWER(email)',
            'Business Rule': 'Convert to lowercase',
            'Join Condition': '',
            'Filter Condition': 'email IS NOT NULL'
        },
        {
            'Source Table': 'addresses',
            'Target Table': 'dim_customer',
            'Source Column': 'street',
            'Target Column': 'address',
            'Data Type': 'TEXT',
            'Transformation': "CONCAT(street, ', ', city, ', ', state, ' ', zip_code)",
            'Business Rule': 'Full address concatenation',
            'Join Condition': 'customers.customer_id = addresses.customer_id',
            'Filter Condition': ''
        },
        {
            'Source Table': 'customers',
            'Target Table': 'dim_customer',
            'Source Column': 'status',
            'Target Column': 'is_active',
            'Data Type': 'BOOLEAN',
            'Transformation': "CASE WHEN status = 'ACTIVE' THEN 1 ELSE 0 END",
            'Business Rule': 'Convert status to boolean',
            'Join Condition': '',
            'Filter Condition': "status IN ('ACTIVE', 'INACTIVE')"
        }
    ]
    
    # Sample data for sales fact mapping
    sales_mapping = [
        {
            'Source Table': 'orders',
            'Target Table': 'fact_sales',
            'Source Column': 'order_id',
            'Target Column': 'order_key',
            'Data Type': 'BIGINT',
            'Transformation': 'Direct mapping',
            'Business Rule': 'Primary key for fact table',
            'Join Condition': '',
            'Filter Condition': ''
        },
        {
            'Source Table': 'orders',
            'Target Table': 'fact_sales',
            'Source Column': 'customer_id',
            'Target Column': 'customer_key',
            'Data Type': 'INT',
            'Transformation': 'Foreign key reference',
            'Business Rule': 'Must exist in dim_customer',
            'Join Condition': 'orders.customer_id = customers.customer_id',
            'Filter Condition': ''
        },
        {
            'Source Table': 'orders',
            'Target Table': 'fact_sales',
            'Source Column': 'order_date',
            'Target Column': 'date_key',
            'Data Type': 'DATE',
            'Transformation': 'DATE(order_date)',
            'Business Rule': 'Extract date only',
            'Join Condition': '',
            'Filter Condition': 'order_date >= 2020-01-01'
        },
        {
            'Source Table': 'order_items',
            'Target Table': 'fact_sales',
            'Source Column': 'quantity',
            'Target Column': 'quantity',
            'Data Type': 'INT',
            'Transformation': 'SUM(quantity)',
            'Business Rule': 'Aggregate by order',
            'Join Condition': 'orders.order_id = order_items.order_id',
            'Filter Condition': 'quantity > 0'
        },
        {
            'Source Table': 'order_items',
            'Target Table': 'fact_sales',
            'Source Column': 'unit_price',
            'Target Column': 'total_amount',
            'Data Type': 'DECIMAL(10,2)',
            'Transformation': 'SUM(quantity * unit_price)',
            'Business Rule': 'Calculate total order amount',
            'Join Condition': 'orders.order_id = order_items.order_id',
            'Filter Condition': 'unit_price > 0'
        }
    ]
    
    # Product dimension mapping
    product_mapping = [
        {
            'Source Table': 'products',
            'Target Table': 'dim_product',
            'Source Column': 'product_id',
            'Target Column': 'product_key',
            'Data Type': 'INT',
            'Transformation': 'Direct mapping',
            'Business Rule': 'Primary key',
            'Join Condition': '',
            'Filter Condition': ''
        },
        {
            'Source Table': 'products',
            'Target Table': 'dim_product',
            'Source Column': 'product_name',
            'Target Column': 'product_name',
            'Data Type': 'VARCHAR(255)',
            'Transformation': 'TRIM(UPPER(product_name))',
            'Business Rule': 'Clean and standardize name',
            'Join Condition': '',
            'Filter Condition': 'product_name IS NOT NULL'
        },
        {
            'Source Table': 'categories',
            'Target Table': 'dim_product',
            'Source Column': 'category_name',
            'Target Column': 'category',
            'Data Type': 'VARCHAR(100)',
            'Transformation': 'Direct mapping',
            'Business Rule': 'Product category',
            'Join Condition': 'products.category_id = categories.category_id',
            'Filter Condition': ''
        },
        {
            'Source Table': 'products',
            'Target Table': 'dim_product',
            'Source Column': 'price',
            'Target Column': 'current_price',
            'Data Type': 'DECIMAL(8,2)',
            'Transformation': 'ROUND(price, 2)',
            'Business Rule': 'Current product price',
            'Join Condition': '',
            'Filter Condition': 'price > 0'
        }
    ]
    
    # Create Excel file with multiple sheets
    output_path = Path('examples/sample_mapping_document.xlsx')
    output_path.parent.mkdir(exist_ok=True)
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # Customer dimension sheet
        pd.DataFrame(customer_mapping).to_excel(
            writer, sheet_name='Customer Dimension', index=False
        )
        
        # Sales fact sheet
        pd.DataFrame(sales_mapping).to_excel(
            writer, sheet_name='Sales Fact', index=False
        )
        
        # Product dimension sheet
        pd.DataFrame(product_mapping).to_excel(
            writer, sheet_name='Product Dimension', index=False
        )
    
    print(f"Sample mapping document created: {output_path}")
    
    # Also create a simple single-sheet example
    simple_output = Path('examples/simple_mapping.xlsx')
    pd.DataFrame(customer_mapping).to_excel(simple_output, index=False)
    print(f"Simple mapping document created: {simple_output}")


if __name__ == "__main__":
    create_sample_mapping()