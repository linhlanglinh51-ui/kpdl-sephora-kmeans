SELECT
    (SELECT SUM(Quantity) FROM dbo.FactSales) AS Fact_Total_Quantity,
    (SELECT SUM(Total_Quantity) FROM dbo.vw_ProductConsumption) AS View_Total_Quantity,
    (SELECT SUM(Revenue_USD) FROM dbo.FactSales) AS Fact_Total_Revenue,
    (SELECT SUM(Total_Revenue_USD) FROM dbo.vw_ProductConsumption) AS View_Total_Revenue,
    (SELECT SUM(Profit) FROM dbo.FactSales) AS Fact_Total_Profit,
    (SELECT SUM(Total_Profit) FROM dbo.vw_ProductConsumption) AS View_Total_Profit;
GO