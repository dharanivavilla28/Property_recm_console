# Real Estate Property Recommendation System

A comprehensive Python console application with SQLite database for property recommendations, statistical analysis, and data visualization.

## Features

### 🏠 Core Functionality
- **User Interview System**: 7-8 questions to understand buyer preferences
  - Budget range
  - Preferred location
  - Bedrooms & bathrooms requirements
  - Property type preference
  - Must-have features
  - Commute needs
  - Purchase timeline

### 📊 Database Schema
- **buyers**: Buyer profiles and preferences
- **sellers**: Seller information
- **properties**: Property listings with details
- **locations**: Location data (Hyderabad areas)
- **admins**: Administrator accounts
- **property_reviews**: Property reviews and ratings

### 🎯 Recommendation Engine
- **Top 5 Trending Locations**: Weighted scoring algorithm considers:
  - Property availability
  - Price match with budget
  - Location popularity
  - Price value (per sqft)
  - Preference matching

### 📈 Visualizations
- **Price Distribution Charts**: Overall and by property type
- **Location Trend Plots**: Property counts, average prices, price per sqft
- **Correlation Matrix**: Feature relationships heatmap
- **R² Analysis**: Actual vs predicted price plots with residuals

### 🔬 Statistical Analysis
- **Multivariate Regression Model**: Price prediction using:
  - Area (sqft)
  - Bedrooms & bathrooms
  - Year built
  - Parking spaces
  - Location popularity
  - Location average price
- **Complete Metrics**:
  - R² and Adjusted R² scores
  - RMSE, MAE, MSE
  - P-values for all coefficients
  - Statistical significance indicators

## Installation

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Run the application**:
```bash
python main.py
```

## Usage

### Main Menu Options

1. **Start Property Search**: Complete the interview and get location recommendations
2. **View Location Trends**: Generate location trend visualizations
3. **Generate All Visualizations**: Create all charts (price distribution, trends, correlation matrix)
4. **Run Statistical Analysis**: Build regression model and view statistical summary
5. **View Database Summary**: See database statistics
6. **Exit**: Close the application

### Example Workflow

1. Run `python main.py`
2. Select option 1 to start property search
3. Answer the 7-8 interview questions
4. View top 5 recommended locations with property details
5. Select option 3 to generate visualizations
6. Select option 4 for statistical analysis

## Database

The system uses SQLite (`real_estate.db`). On first run, it automatically:
- Creates all required tables
- Seeds Hyderabad location data (15+ areas)
- Generates 200 sample properties
- Creates sample sellers and admin accounts

## Output Files

Visualizations are saved in the `visualizations/` directory:
- `price_distribution.png`: Price distribution charts
- `location_trends.png`: Location analysis plots
- `correlation_matrix.png`: Feature correlation heatmap
- `r2_analysis.png`: Regression model visualization

## Hyderabad Locations Included

- Hitech City
- Gachibowli
- Kondapur
- Banjara Hills
- Jubilee Hills
- Manikonda
- Financial District
- Kukatpally
- Secunderabad
- And more...

## Technical Details

- **Database**: SQLite3
- **Data Analysis**: Pandas, NumPy
- **Visualization**: Matplotlib, Seaborn
- **Machine Learning**: Scikit-learn (Linear Regression)
- **Statistics**: SciPy

## Requirements

- Python 3.8+
- See `requirements.txt` for package versions

