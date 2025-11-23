# Real-Time Dataset Features

## Overview

The system now supports importing and working with real-time datasets from CSV files, making it perfect for research paper work.

## New Features Added

### 1. CSV Data Import (`data_importer.py`)
- **Import Locations**: Import location data from CSV files
- **Import Properties**: Import property listings from CSV files
- **Export Data**: Export database tables to CSV for external analysis
- **CSV Templates**: Generate template files for easy data preparation

### 2. Enhanced Main Application
- **Menu Option 6**: Import Real-Time Dataset (CSV)
- **Menu Option 7**: Export Database to CSV
- Integrated data import/export functionality

### 3. Standalone Import Script (`import_data.py`)
- Dedicated tool for data import/export operations
- Can be used independently for batch operations

### 4. Research Documentation
- **RESEARCH_DATA_GUIDE.md**: Comprehensive guide for using real datasets
- Data collection tips
- Research paper integration guidelines
- Data sources recommendations

## Quick Usage

### Import Your Real Data

1. **Create Templates**:
   ```bash
   python import_data.py
   # Choose option 3
   ```

2. **Edit Templates** with your real data:
   - `csv_templates/locations_template.csv`
   - `csv_templates/properties_template.csv`

3. **Import Data**:
   ```bash
   python main.py
   # Choose option 6
   ```

### Export for Analysis

```bash
python main.py
# Choose option 7
```

## Data Format

### Locations CSV:
```csv
name,area,city,pincode,latitude,longitude,avg_price_per_sqft,popularity_score
Hitech City,Madhapur,Hyderabad,500081,17.4486,78.3908,6500,0.9
```

### Properties CSV:
```csv
seller_id,location_name,title,property_type,bedrooms,bathrooms,area_sqft,price,price_per_sqft,year_built,parking_spaces,status
1,Hitech City,Luxury Apartment,Apartment,3,2,1800,11700000,6500,2020,2,available
```

## Research Paper Benefits

### Statistical Analysis Ready
- ✅ Import real market data
- ✅ Generate regression models with actual data
- ✅ Export results for paper inclusion
- ✅ Professional visualizations

### Data Sources
- Real estate portals (99acres, MagicBricks, etc.)
- Government RERA data
- Research datasets (Kaggle, etc.)
- Market surveys

### Outputs for Research
- Regression coefficients and p-values
- R² and Adjusted R² scores
- Model accuracy metrics (RMSE, MAE, MSE)
- Comprehensive visualizations
- Correlation matrices

## Files Added

1. **data_importer.py** - Core import/export functionality
2. **import_data.py** - Standalone import tool
3. **RESEARCH_DATA_GUIDE.md** - Complete research guide
4. **REALTIME_DATA_FEATURES.md** - This file

## Next Steps for Research

1. Collect real estate data from your sources
2. Format data according to CSV templates
3. Import into the system
4. Run statistical analysis
5. Export visualizations and data
6. Use in your research paper

## Support

See `RESEARCH_DATA_GUIDE.md` for detailed instructions on:
- Data collection
- Data preparation
- Import process
- Export options
- Research paper integration

