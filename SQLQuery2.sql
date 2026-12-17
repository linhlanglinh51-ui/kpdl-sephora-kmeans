USE CosmeticsDW;
GO

CREATE OR ALTER VIEW dbo.vw_ProductConsumption AS
SELECT
    LTRIM(RTRIM(P.Product)) AS Product,
    MAX(P.Brand) AS Representative_Brand,
    MAX(P.Cosmetics_Category) AS Cosmetics_Category,
    COUNT(F.SalesKey) AS Order_Line_Count,
    SUM(F.Quantity) AS Total_Quantity,
    SUM(F.Sales) AS Total_Sales,
    SUM(F.Revenue_USD) AS Total_Revenue_USD,
    SUM(F.Profit) AS Total_Profit,
    AVG(P.Price_USD) AS Avg_Price_USD,
    AVG(F.Discount) AS Avg_Discount
FROM dbo.FactSales AS F
INNER JOIN dbo.DimProduct AS P
    ON F.ProductKey = P.ProductKey
WHERE P.Product IS NOT NULL
  AND LTRIM(RTRIM(P.Product)) <> N''
GROUP BY LTRIM(RTRIM(P.Product));
GO