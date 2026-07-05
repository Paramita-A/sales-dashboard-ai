import random
import os
from datetime import date, timedelta
from django.core.management.base import BaseCommand

PRODUCTS = {
    'Electronics': ['Laptop Pro', 'Wireless Earbuds', 'Smart Watch', 'Tablet X', 'USB-C Hub'],
    'Furniture':   ['Office Chair', 'Standing Desk', 'Bookshelf', 'Monitor Stand'],
    'Stationery':  ['Notebook Pack', 'Pen Set', 'Desk Organizer', 'Sticky Notes'],
    'Clothing':    ['Formal Shirt', 'Casual Tee', 'Denim Jeans', 'Sneakers'],
}
REGIONS  = ['North', 'South', 'East', 'West', 'Central']
REPS     = ['Alice', 'Bob', 'Carol', 'David', 'Eva', 'Frank']

UNIT_PRICES = {
    'Laptop Pro': 65000, 'Wireless Earbuds': 4500, 'Smart Watch': 18000,
    'Tablet X': 28000,   'USB-C Hub': 1800,
    'Office Chair': 8500, 'Standing Desk': 22000, 'Bookshelf': 6500, 'Monitor Stand': 3200,
    'Notebook Pack': 350, 'Pen Set': 250,  'Desk Organizer': 900, 'Sticky Notes': 120,
    'Formal Shirt': 1400, 'Casual Tee': 650, 'Denim Jeans': 2200, 'Sneakers': 3500,
}


class Command(BaseCommand):
    help = 'Generate a sample sales CSV for testing the dashboard.'

    def handle(self, *args, **options):
        rows = []
        start = date(2024, 1, 1)

        for _ in range(500):
            d    = start + timedelta(days=random.randint(0, 364))
            cat  = random.choice(list(PRODUCTS.keys()))
            prod = random.choice(PRODUCTS[cat])
            qty  = random.randint(1, 20)
            price = UNIT_PRICES[prod]
            # small random price variation
            price = int(price * random.uniform(0.9, 1.1))
            rows.append({
                'Date':       d.strftime('%Y-%m-%d'),
                'Product':    prod,
                'Category':   cat,
                'Region':     random.choice(REGIONS),
                'Sales_Rep':  random.choice(REPS),
                'Units_Sold': qty,
                'Unit_Price': price,
                'Revenue':    qty * price,
            })

        # Sort by date
        rows.sort(key=lambda r: r['Date'])

        out_dir  = os.path.join(os.getcwd(), 'sample_data')
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, 'sample_sales.csv')

        headers = ['Date', 'Product', 'Category', 'Region', 'Sales_Rep', 'Units_Sold', 'Unit_Price', 'Revenue']
        with open(out_path, 'w') as f:
            f.write(','.join(headers) + '\n')
            for r in rows:
                f.write(','.join(str(r[h]) for h in headers) + '\n')

        self.stdout.write(self.style.SUCCESS(
            f'Sample CSV created: {out_path}  ({len(rows)} rows)\n'
            f'Upload it at http://127.0.0.1:8000/upload/'
        ))
