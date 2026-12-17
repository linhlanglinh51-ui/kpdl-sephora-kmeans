SELECT
    COUNT(*) AS TotalRows,
    COUNT(DISTINCT Product) AS DistinctProducts,
    SUM(CASE WHEN Order_Line_Count IS NULL THEN 1 ELSE 0 END) AS Null_OrderCount,
    SUM(CASE WHEN Total_Quantity IS NULL THEN 1 ELSE 0 END) AS Null_Quantity,
    SUM(CASE WHEN Total_Revenue_USD IS NULL THEN 1 ELSE 0 END) AS Null_Revenue,
    SUM(CASE WHEN Total_Profit IS NULL THEN 1 ELSE 0 END) AS Null_Profit,
    SUM(CASE WHEN Avg_Price_USD IS NULL THEN 1 ELSE 0 END) AS Null_Price,
    SUM(CASE WHEN Avg_Discount IS NULL THEN 1 ELSE 0 END) AS Null_Discount
FROM dbo.vw_ProductConsumption;
GO