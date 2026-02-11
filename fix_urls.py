import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))

# Real URLs from the user
REPLACEMENTS = {
    # Exact matches first
    'https://auto.ae/sale/add': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/compare': 'https://auto.ae/compare/cars/',
    'https://auto.ae/dashboard': 'https://auto.ae/sale/my/',
    'https://auto.ae/leads': 'https://auto.ae/sale/my/',
    'https://auto.ae/reputation': 'https://auto.ae/showrooms/all/',
    'https://auto.ae/rent': 'https://auto.ae/rent/car/',
    'https://auto.ae/sale/vrp': 'https://auto.ae/sale/vrp/',
    
    # Fake pages -> nearest real page
    'https://auto.ae/safety/payment': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/safety': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/trust': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/support': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/privacy': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/about': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/buying': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/service': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/green': 'https://auto.ae/catalog/',
    'https://auto.ae/map': 'https://auto.ae/catalog/',
    'https://auto.ae/catalog/compare': 'https://auto.ae/compare/cars/',
    'https://auto.ae/tips/viewing': 'https://auto.ae/blog/car/',
    'https://auto.ae/tips/selling': 'https://auto.ae/blog/car/',
    'https://auto.ae/help/verification': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/guidelines/photos': 'https://auto.ae/blog/car/',
    'https://auto.ae/dealer': 'https://auto.ae/showrooms/all/',
    'https://auto.ae/guides/gcc': 'https://auto.ae/blog/car/',
    'https://auto.ae/guides/commute': 'https://auto.ae/blog/car/',
    'https://auto.ae/guides/city': 'https://auto.ae/blog/car/',
    'https://auto.ae/guides/climate': 'https://auto.ae/blog/car/',
    'https://auto.ae/guides/offroad': 'https://auto.ae/catalog/',
    'https://auto.ae/policy': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/community': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/valuation': 'https://auto.ae/sale/car/all/',
    'https://auto.ae/rules': 'https://auto.ae/sale/car/all/',
}

# Also fix the catalog URL to have trailing slash
REPLACEMENTS['https://auto.ae/catalog)'] = 'https://auto.ae/catalog/)'

changes = 0

for root, dirs, files in os.walk(BASE):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Sort by length descending to match longer URLs first
        for old_url, new_url in sorted(REPLACEMENTS.items(), key=lambda x: -len(x[0])):
            if old_url in content:
                content = content.replace(old_url, new_url)
        
        # Fix catalog URLs without trailing slash
        content = content.replace('https://auto.ae/catalog)', 'https://auto.ae/catalog/)')
        
        if content != original:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            changes += 1
            print(f'Fixed: {os.path.relpath(fpath, BASE)}')

print(f'\nTotal files fixed: {changes}')
