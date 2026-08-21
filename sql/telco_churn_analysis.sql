-- =====================================================================
-- TELCO CUSTOMER CHURN ANALYSIS - MYSQL SETUP + EXPLORATORY QUERIES
-- =====================================================================

-- STEP 1: Create the database
CREATE DATABASE IF NOT EXISTS telco_churn;
USE telco_churn;

-- STEP 2: Create the table matching the CSV structure
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    customerID              VARCHAR(20) PRIMARY KEY,
    gender                  VARCHAR(10),
    SeniorCitizen           TINYINT,
    Partner                 VARCHAR(5),
    Dependents              VARCHAR(5),
    tenure                  INT,
    PhoneService            VARCHAR(5),
    MultipleLines           VARCHAR(20),
    InternetService         VARCHAR(15),
    OnlineSecurity          VARCHAR(20),
    OnlineBackup            VARCHAR(20),
    DeviceProtection        VARCHAR(20),
    TechSupport             VARCHAR(20),
    StreamingTV             VARCHAR(20),
    StreamingMovies         VARCHAR(20),
    Contract                VARCHAR(20),
    PaperlessBilling        VARCHAR(5),
    PaymentMethod           VARCHAR(30),
    MonthlyCharges          DECIMAL(8,2),
    TotalCharges            DECIMAL(10,2),
    NumComplaintsLast90Days INT,
    RecentUsageChangePct    DECIMAL(6,1),
    Churn                   VARCHAR(5)
);

-- STEP 3: Import the CSV data
-- OPTION A (easiest): In MySQL Workbench, right-click "customers" table under
-- telco_churn schema -> "Table Data Import Wizard" -> select telco_churn.csv
-- -> map columns (they should auto-match) -> Next -> Finish.

-- OPTION B (command line): Enable local file loading, then run LOAD DATA.
-- In MySQL client (adjust the file path to where your CSV actually is):
--   SET GLOBAL local_infile = 1;
-- Then reconnect with: mysql --local-infile=1 -u root -p telco_churn

LOAD DATA LOCAL INFILE '/path/to/telco_churn.csv'
INTO TABLE customers
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- Quick sanity check
SELECT COUNT(*) AS total_rows FROM customers;
SELECT * FROM customers LIMIT 5;


-- =====================================================================
-- STEP 4: EXPLORATORY SQL QUERIES
-- =====================================================================

-- 4.1 Overall churn rate
SELECT
    Churn,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customers), 1) AS pct
FROM customers
GROUP BY Churn;

-- 4.2 Churn rate by contract type
SELECT
    Contract,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- 4.3 Churn rate by tenure bucket (how loyal are new vs long-term customers?)
SELECT
    CASE
        WHEN tenure <= 6  THEN '0-6 months'
        WHEN tenure <= 12 THEN '7-12 months'
        WHEN tenure <= 24 THEN '13-24 months'
        WHEN tenure <= 48 THEN '25-48 months'
        ELSE '49+ months'
    END AS tenure_bucket,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY tenure_bucket
ORDER BY MIN(tenure);

-- 4.4 Average monthly charges: churned vs retained customers
SELECT
    Churn,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges,
    ROUND(AVG(TotalCharges), 2) AS avg_total_charges
FROM customers
GROUP BY Churn;

-- 4.5 Churn rate by internet service type
SELECT
    InternetService,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;

-- 4.6 Churn rate by payment method (electronic check is often the riskiest)
SELECT
    PaymentMethod,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;

-- 4.7 High-risk customers: multiple complaints AND usage decline
SELECT
    customerID, Contract, tenure, MonthlyCharges,
    NumComplaintsLast90Days, RecentUsageChangePct, Churn
FROM customers
WHERE NumComplaintsLast90Days >= 2
  AND RecentUsageChangePct < -10
ORDER BY NumComplaintsLast90Days DESC, RecentUsageChangePct ASC
LIMIT 20;

-- 4.8 Revenue at risk: total monthly revenue currently lost to churned customers
SELECT
    ROUND(SUM(MonthlyCharges), 2) AS monthly_revenue_lost_to_churn
FROM customers
WHERE Churn = 'Yes';

-- 4.9 Complaint count vs churn rate (does more complaints -> more churn?)
SELECT
    NumComplaintsLast90Days,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS churn_rate_pct
FROM customers
GROUP BY NumComplaintsLast90Days
ORDER BY NumComplaintsLast90Days;
