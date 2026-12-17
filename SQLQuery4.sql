SELECT
    MIN(Order_Line_Count) AS Min_OrderCount,
    MAX(Order_Line_Count) AS Max_OrderCount,
    MIN(Total_Quantity) AS Min_Qty,
    MAX(Total_Quantity) AS Max_Qty,
    MIN(Total_Revenue_USD) AS Min_Revenue,
    MAX(Total_Revenue_USD) AS Max_Revenue,
    MIN(Total_Profit) AS Min_Profit,
    MAX(Total_Profit) AS Max_Profit,
    MIN(Avg_Price_USD) AS Min_Price,
    MAX(Avg_Price_USD) AS Max_Price,
    SUM(CASE WHEN Total_Quantity <= 0 THEN 1 ELSE 0 END) AS NonPositive_Qty_Rows,
    SUM(CASE WHEN Total_Profit < 0 THEN 1 ELSE 0 END) AS Negative_Profit_Rows
FROM dbo.vw_ProductConsumption;
GO