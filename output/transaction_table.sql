Here is the generated SQL script based on the provided mapping specification:

```sql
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
    txn_id AS transaction_id, -- Convert source column to target column name
    DATE(txn_date) AS transaction_date, -- Convert datetime to date
    CAST(txn_amount AS DECIMAL(12,2)) AS amount, -- Convert numeric data type
    txn_type AS transaction_type, -- No conversion needed for string data type
    created_by AS created_user  -- No conversion needed for string data type
FROM 
    -- Replace this with the actual source table(s)
    your_source_table;

-- Create an index on the transaction_date column for performance optimization
CREATE INDEX idx_transaction_date ON transactions (transaction_date);

-- Add error handling to ensure the script does not fail in case of errors
BEGIN TRY
    -- Perform any additional transformations or calculations as needed
END TRY
BEGIN CATCH
    -- Handle and log any errors that occur during execution
    DECLARE @ErrorMessage NVARCHAR(4000);
    SET @ErrorMessage = ERROR_MESSAGE();
    RAISERROR (@ErrorMessage, 16, 1);
END CATCH;
```

This script creates a temporary table `transactions` to hold the transformed data. It then defines the transformation logic using a SELECT statement that maps the source columns to the target columns. The script includes comments explaining each step of the transformation process.

The script also includes an index on the `transaction_date` column for performance optimization, as well as error handling to ensure that the script does not fail in case of errors.