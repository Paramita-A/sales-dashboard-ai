import pandas as pd
import json
import re


# ── Column name patterns to auto-detect 
DATE_PATTERNS     = ['date', 'order_date', 'sale_date', 'transaction_date',
                     'month', 'period', 'created_at', 'created']
REVENUE_PATTERNS  = ['revenue', 'amount', 'total', 'sales', 'value',
                     'price', 'gmv', 'income', 'earning', 'total_amount',
                     'total_sales', 'sale_amount', 'net_sales']
PRODUCT_PATTERNS  = ['product', 'item', 'product_name', 'sku',
                     'name', 'goods', 'title']
CATEGORY_PATTERNS = ['category', 'type', 'product_type', 'department',
                     'segment', 'group', 'class']
REGION_PATTERNS   = ['region', 'area', 'zone', 'location', 'city',
                     'state', 'country', 'territory', 'branch']
UNITS_PATTERNS    = ['units', 'quantity', 'qty', 'count',
                     'units_sold', 'sold', 'volume']


def _find_column(df_columns, patterns):
    """Return the first column name (case-insensitive) that matches any pattern."""
    cols_lower = {c.lower(): c for c in df_columns}
    for pat in patterns:
        if pat in cols_lower:
            return cols_lower[pat]
        # partial match fallback
        for col_lower, col_orig in cols_lower.items():
            if pat in col_lower:
                return col_orig
    return None


def _safe_float(val):
    """Convert numpy/pandas numeric to plain Python float."""
    try:
        return round(float(val), 2)
    except (TypeError, ValueError):
        return 0.0


def _safe_int(val):
    try:
        return int(val)
    except (TypeError, ValueError):
        return 0


def process_csv(filepath):
   
    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        return {'error': f'Could not read CSV file: {str(e)}'}

    if df.empty:
        return {'error': 'The uploaded CSV file is empty.'}

    # ── Strip whitespace from column names ────────────────────────────
    df.columns = df.columns.str.strip()

    # ── Auto-detect columns ───────────────────────────────────────────
    date_col     = _find_column(df.columns, DATE_PATTERNS)
    revenue_col  = _find_column(df.columns, REVENUE_PATTERNS)
    product_col  = _find_column(df.columns, PRODUCT_PATTERNS)
    category_col = _find_column(df.columns, CATEGORY_PATTERNS)
    region_col   = _find_column(df.columns, REGION_PATTERNS)
    units_col    = _find_column(df.columns, UNITS_PATTERNS)

    if revenue_col is None:
        # try to pick any numeric column as revenue fallback
        num_cols = df.select_dtypes(include='number').columns.tolist()
        if num_cols:
            revenue_col = num_cols[0]
        else:
            return {'error': 'No numeric column found for revenue/sales. Please check your CSV.'}

    # ── Clean revenue column ──────────────────────────────────────────
    df[revenue_col] = (
        df[revenue_col]
        .astype(str)
        .str.replace(r'[₹$,\s]', '', regex=True)
        .replace('', '0')
    )
    df[revenue_col] = pd.to_numeric(df[revenue_col], errors='coerce').fillna(0)

    # ── Clean units column ────────────────────────────────────────────
    if units_col:
        df[units_col] = pd.to_numeric(df[units_col], errors='coerce').fillna(0)

    # ── Parse date column ─────────────────────────────────────────────
    date_range_str = 'N/A'
    monthly_chart  = {'labels': [], 'data': []}

    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        df_dated = df.dropna(subset=[date_col])

        if not df_dated.empty:
            date_range_str = (
                f"{df_dated[date_col].min().strftime('%b %Y')} – "
                f"{df_dated[date_col].max().strftime('%b %Y')}"
            )
            # Monthly revenue trend
            df_dated = df_dated.copy()
            df_dated['_month'] = df_dated[date_col].dt.to_period('M')
            monthly = (
                df_dated.groupby('_month')[revenue_col]
                .sum()
                .sort_index()
            )
            monthly_chart = {
                'labels': [str(p) for p in monthly.index],
                'data':   [_safe_float(v) for v in monthly.values],
            }

    # ── KPIs ──────────────────────────────────────────────────────────
    total_revenue  = _safe_float(df[revenue_col].sum())
    total_orders   = _safe_int(len(df))
    avg_order_val  = _safe_float(total_revenue / total_orders) if total_orders else 0

    # Best month from monthly chart
    best_month = 'N/A'
    if monthly_chart['data']:
        best_idx   = monthly_chart['data'].index(max(monthly_chart['data']))
        best_month = monthly_chart['labels'][best_idx]

    # Top product
    top_product = 'N/A'
    top_products_list = []
    if product_col:
        prod_rev = (
            df.groupby(product_col)[revenue_col]
            .sum()
            .sort_values(ascending=False)
        )
        if not prod_rev.empty:
            top_product = str(prod_rev.index[0])
            top_n = prod_rev.head(8)
            for prod, rev in top_n.items():
                row = {'name': str(prod), 'revenue': _safe_float(rev)}
                if units_col:
                    units = df[df[product_col] == prod][units_col].sum()
                    row['units'] = _safe_int(units)
                top_products_list.append(row)

    # Top region
    top_region = 'N/A'
    region_chart = {'labels': [], 'data': []}
    if region_col:
        reg_rev = (
            df.groupby(region_col)[revenue_col]
            .sum()
            .sort_values(ascending=False)
        )
        if not reg_rev.empty:
            top_region   = str(reg_rev.index[0])
            region_chart = {
                'labels': [str(r) for r in reg_rev.index],
                'data':   [_safe_float(v) for v in reg_rev.values],
            }

    # Category chart
    category_chart = {'labels': [], 'data': []}
    if category_col:
        cat_rev = (
            df.groupby(category_col)[revenue_col]
            .sum()
            .sort_values(ascending=False)
        )
        category_chart = {
            'labels': [str(c) for c in cat_rev.index],
            'data':   [_safe_float(v) for v in cat_rev.values],
        }
    elif product_col:
        # fallback: use product revenue as bar chart
        prod_rev_top = (
            df.groupby(product_col)[revenue_col]
            .sum()
            .sort_values(ascending=False)
            .head(8)
        )
        category_chart = {
            'labels': [str(p) for p in prod_rev_top.index],
            'data':   [_safe_float(v) for v in prod_rev_top.values],
        }

    # ── AI context summary ────────────────────────────────────────────
    detected = {k: v for k, v in {
        'Date column': date_col,
        'Revenue column': revenue_col,
        'Product column': product_col,
        'Category column': category_col,
        'Region column': region_col,
        'Units column': units_col,
    }.items() if v}

    top_prods_text = ', '.join(
        f"{p['name']} (₹{p['revenue']:,.0f})"
        for p in top_products_list[:5]
    )

    ai_context = f"""
Sales dataset analysis summary:
- Total rows: {total_orders}
- Columns: {', '.join(df.columns.tolist())}
- Date range: {date_range_str}
- Total Revenue: ₹{total_revenue:,.2f}
- Total Transactions/Orders: {total_orders}
- Average Order Value: ₹{avg_order_val:,.2f}
- Best performing month: {best_month}
- Top product by revenue: {top_product}
- Top region by revenue: {top_region}
- Top 5 products: {top_prods_text}
- Revenue by region: {', '.join(f"{r}: ₹{v:,.0f}" for r, v in zip(region_chart['labels'][:5], region_chart['data'][:5]))}
- Monthly trend: {', '.join(f"{l}: ₹{d:,.0f}" for l, d in zip(monthly_chart['labels'][-6:], monthly_chart['data'][-6:]))}
""".strip()

    return {
        'error': None,
        'kpis': {
            'total_revenue':  total_revenue,
            'total_orders':   total_orders,
            'avg_order_val':  avg_order_val,
            'best_month':     best_month,
            'top_product':    top_product,
            'top_region':     top_region,
            'date_range':     date_range_str,
            'detected_cols':  detected,
        },
        'charts': {
            'monthly_revenue':   monthly_chart,
            'category_revenue':  category_chart,
            'region_revenue':    region_chart,
        },
        'top_products': top_products_list,
        'ai_context':   ai_context,
        'columns':      df.columns.tolist(),
        'row_count':    total_orders,
    }
