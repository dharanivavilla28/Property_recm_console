# Research Data Guide

This guide explains how to import and use real-time datasets for your research paper.

## Overview

The system supports importing real estate data from CSV files, making it easy to use actual market data for research purposes.

## Quick Start

### 1. Create CSV Templates

Run the data importer to create template files:

```bash
python import_data.py
```

Choose option 3 to create templates. This will create:
- `csv_templates/locations_template.csv`
- `csv_templates/properties_template.csv`

### 2. Prepare Your Data

Edit the template files with your real data:

#### Locations CSV Format:
```csv
name,area,city,pincode,latitude,longitude,avg_price_per_sqft,popularity_score
Hitech City,Madhapur,Hyderabad,500081,17.4486,78.3908,6500,0.9
Gachibowli,Gachibowli,Hyderabad,500032,17.4225,78.3494,7200,0.95
```

#### Properties CSV Format:
```csv
seller_id,location_name,title,property_type,bedrooms,bathrooms,area_sqft,price,price_per_sqft,year_built,parking_spaces,status
1,Hitech City,Luxury Apartment,Apartment,3,2,1800,11700000,6500,2020,2,available
1,Gachibowli,Modern Villa,Villa,4,3,2500,18000000,7200,2021,3,available
```

### 3. Import Data

#### Option A: Using the Main Application
1. Run `python main.py`
2. Choose option 6: "Import Real-Time Dataset (CSV)"
3. Select what to import (locations or properties)
4. Provide the path to your CSV file

#### Option B: Using the Import Script
```bash
python import_data.py
```

## Data Sources for Research

### Recommended Data Sources:

1. **Government Data:**
   - Real Estate Regulatory Authority (RERA) data
   - Municipal corporation property records
   - Land registration office data

2. **Real Estate Portals:**
   - 99acres.com
   - MagicBricks
   - Housing.com
   - CommonFloor

3. **APIs:**
   - Real estate APIs (if available)
   - Government open data portals

4. **Research Datasets:**
   - Kaggle real estate datasets
   - Academic research databases
   - Property valuation datasets

## Data Collection Tips

### For Locations:
- Collect actual coordinates (latitude/longitude)
- Use real average prices per sqft from market surveys
- Calculate popularity scores based on:
  - Number of listings
  - Average time on market
  - Price appreciation trends
  - Infrastructure development

### For Properties:
- Include actual property listings
- Use real transaction prices (if available)
- Collect data on:
  - Property age (year_built)
  - Actual area measurements
  - Amenities and features
  - Transaction dates

## Data Validation

Before importing, ensure:
- ✅ All required fields are filled
- ✅ Numeric values are valid numbers
- ✅ Location names match between files
- ✅ Prices are in consistent currency (₹)
- ✅ Dates are in valid format
- ✅ No duplicate entries (unless intentional)

## Exporting Data for Analysis

You can export database tables to CSV for external analysis:

1. Run `python main.py`
2. Choose option 7: "Export Database to CSV"
3. Select table and output filename

Or use the import script:
```bash
python import_data.py
# Choose option 4
```

## Research Paper Integration

### Statistical Analysis

The system provides:
- **Regression Analysis**: Multivariate linear regression with R², p-values, coefficients
- **Visualizations**: Price distributions, location trends, correlation matrices
- **Model Metrics**: RMSE, MAE, MSE, Adjusted R²

### Data for Research Sections:

1. **Methodology**: Use exported data to describe your dataset
2. **Results**: Use generated visualizations and statistics
3. **Analysis**: Regression coefficients and p-values for significance testing
4. **Discussion**: Model accuracy metrics and feature importance

### Exporting Results:

All visualizations are saved in `visualizations/` directory:
- `regression_analysis.png` - Comprehensive regression dashboard
- `r2_analysis.png` - R² and residuals plots
- `price_distribution.png` - Price analysis
- `location_trends.png` - Location-based trends
- `correlation_matrix.png` - Feature correlations

## Example Research Workflow

1. **Data Collection**: Gather real estate data from sources
2. **Data Preparation**: Format data according to CSV templates
3. **Data Import**: Import using the application
4. **Exploratory Analysis**: Generate visualizations (option 3)
5. **Statistical Analysis**: Run regression analysis (option 4)
6. **Results Export**: Export data and visualizations
7. **Paper Writing**: Use exported results in your research paper

## Data Privacy and Ethics

When using real data:
- ✅ Ensure compliance with data privacy laws
- ✅ Anonymize personal information if required
- ✅ Obtain necessary permissions for data use
- ✅ Cite data sources in your research paper
- ✅ Follow ethical guidelines for research

## Troubleshooting

### Import Errors:
- Check CSV file format matches template
- Ensure location names exist before importing properties
- Verify numeric fields contain valid numbers
- Check file encoding (should be UTF-8)

### Missing Data:
- The system handles missing optional fields
- Required fields: name (locations), title, property_type, price (properties)
- Missing location_name in properties will skip that row

### Performance:
- Large datasets (>10,000 rows) may take time to import
- Consider importing in batches
- Use database export/import for backup

## Support

For research-specific questions:
1. Check the statistical analysis output for model details
2. Export data for external analysis tools (R, SPSS, etc.)
3. Use visualization outputs for paper figures
4. Reference the regression coefficients and p-values in your methodology

## Citation

If using this system in your research, consider citing:
- The statistical methods used (linear regression, etc.)
- Data sources
- Software libraries (scikit-learn, pandas, etc.)

