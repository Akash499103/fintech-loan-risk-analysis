# Loan Default Risk and Profitability Analysis

Analysis of 5,000 digital loans (synthetic practice data) using Python, SQL, Excel and Power BI.

## Business problem
The lender disbursed Rs 58.78 crore and is losing Rs 2.46 crore. Which loans cause the loss, and what policy can fix it?

## Dashboard
![Power BI dashboard](powerbi/dashboard.png)

## Key findings
- Default rate is 53.6% below a credit score of 600 and 0.8% at 750 and above.
- DSA Agent is the riskiest channel, with a 20.2% default rate.
- In a historical simulation, a minimum score of 675 changes a Rs 2.46 crore loss to a Rs 1.08 crore profit. Default rate falls from 15.2% to 4.9%, and approvals fall to 57.8%.
- Logistic regression default model: ROC AUC 0.836.

## Project structure
| Folder | Content |
| --- | --- |
| data | Raw customer and loan files |
| python | Data generation, cleaning, model and policy test |
| sql | Business queries (CTEs and window functions) |
| excel | KPI report and policy simulator |
| powerbi | Dashboard and DAX measures |
| output | Clean data and query results |

## How to run
```
pip install -r requirements.txt
python python/analysis.py
```

## Limitations
The data is synthetic and the profit calculation uses simplified assumptions, so real results would differ.
