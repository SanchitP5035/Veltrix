
# Veltrix — Business Intelligence Platform

Veltrix is a full-stack business intelligence and sales analytics platform that transforms business spreadsheets into interactive dashboards, predictive forecasts and actionable insights.

## Features

- Executive dashboard with interactive KPI navigation
- CSV and Excel data import
- Intelligent column mapping and data validation
- Sales, revenue and profitability analytics
- Country, state and city-level geographical intelligence
- Product and customer performance analysis
- Logistics and shipping intelligence
- Sales forecasting using machine learning
- Automated rule-based business insights
- Downloadable PDF and Excel reports
- Responsive dark-themed user interface

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Analytics and data processing |
| Pandas & NumPy | Data transformation |
| Scikit-learn | Predictive forecasting |
| FastAPI | Backend REST API |
| React & TypeScript | Frontend |
| Tailwind CSS | User interface styling |
| Recharts | Interactive visualizations |
| SQLite & SQL | Exploratory database analytics |
| ReportLab | PDF generation |
| OpenPyXL | Excel reporting |

## Validation Results

Veltrix was tested using the Global Superstore dataset.

| Metric | Result |
|---|---:|
| Transactions | 51,290 |
| Countries and territories | 147 |
| Total Revenue | 12,642,501.91 |
| Total Profit | 1,467,457.29 |
| Profit Margin | 11.61% |
| Unique Orders | 25,035 |
| Unique Customers | 1,590 |
| Units Sold | 178,312 |

## Architecture

React Frontend → FastAPI Backend → Analytics Engine → Business Insights

## Local Installation

Install Python dependencies:

```bash
python -m pip install -r requirements-veltrix.txt
```

Start the backend from the project root:

```bash
python -m uvicorn Backend.main:app --reload
```

Start the frontend in a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

## Data Requirements

Veltrix supports CSV, XLS and XLSX files.

Required fields:

- Sales or revenue
- Order date

Additional fields unlock more advanced analytics.

Third-party datasets and geographical boundary files are excluded from this repository pending redistribution review.

## Current Status

Functional business intelligence portfolio prototype.

Production authentication, security hardening and cloud deployment are planned.

## Developer

**Sanchit Satish Patil**

B.Tech CSE — AI & Analytics

MIT ADT University, Pune, India

GitHub: https://github.com/SanchitP5035
