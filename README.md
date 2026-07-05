# Sales Insight AI

A data analysis web app — upload any sales CSV and get an instant dashboard with charts, KPIs, and an AI assistant you can ask questions about your data.

Built with Django, Pandas, and Google Gemini API.

## What it does

- Upload a sales CSV file (any format — the app auto-detects date, revenue, product, region columns)
- Instantly generates:
  - 4 KPI cards (total revenue, total transactions, avg order value, best month)
  - Line chart: monthly revenue trend
  - Bar chart: revenue by category or product
  - Doughnut chart: revenue by region
  - Top products table
- AI auto-generates 3 business insights from your data on page load
- Chat-style Q&A: ask any question about your dataset and get a specific answer with numbers
- Saves conversation history per dataset
- Multiple datasets: upload and switch between different CSV files

## Why I built it

I wanted to build something that combines the data analysis work I've been doing (Pandas, SQL-style querying) with a real AI integration, since that's where most data tooling is heading. The column auto-detection part was the most interesting challenge — making it work with real-world CSV formats rather than one hardcoded schema.

## Tech stack

- Python / Django
- Pandas (data processing, column detection, KPI calculation)
- Chart.js (line, bar, doughnut charts)
- Google Gemini API — gemini-1.5-flash (free tier, 15 req/min)
- MySQL
- Bootstrap 5

## Project structure

```
dashboard/
  utils/
    data_processor.py   # all Pandas logic — column detection, KPIs, chart data
    ai_helper.py         # Gemini API calls — Q&A and auto-insights
  views.py              # upload, dashboard, AJAX ask endpoint
  models.py             # UploadedDataset, AIConversation
  management/commands/  # generate_sample_csv utility
```

## Running locally

```bash
git clone https://github.com/Paramita-A/sales-dashboard-ai.git
cd sales-dashboard-ai
python -m venv env
env\Scripts\activate        # Windows
pip install -r requirements.txt
```

Create MySQL database:
```sql
CREATE DATABASE sales_dashboard_db CHARACTER SET utf8mb4;
```

Set up environment:
```bash
copy .env.example .env     # Windows  (cp .env.example .env on Mac/Linux)
```

Edit `.env` with your MySQL password and Gemini API key
(free key at https://aistudio.google.com/app/apikey — the app still works without it, just the AI features are disabled).

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Generate a sample CSV to test with:
```bash
python manage.py generate_sample_csv
```
Then upload `sample_data/sample_sales.csv` at http://127.0.0.1:8000/upload/

## Notes

The column detection works by matching common naming patterns — things like `revenue`, `total_sales`, `amount` for the revenue column, and `date`, `order_date`, `created_at` for date. It won't work perfectly on every possible CSV format but handles most standard sales exports from tools like Excel, WooCommerce, or Shopify.

The AI Q&A sends a statistical summary of the data to Gemini, not the raw rows, so it works fast and there's no data privacy concern with sending your entire file to an API.

## What I'd add next

- Export dashboard as PDF
- Upload multiple files and compare them side by side
- More chart types (scatter plot for correlation, histogram for distribution)
- User-selectable X/Y axis columns for custom charts
- Deploy with Docker
