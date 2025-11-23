# Quick Start Guide

## Installation Steps

1. **Install Python packages**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   python main.py
   ```

## First Run

On the first run, the application will:
- Create `real_estate.db` SQLite database
- Create all required tables
- Seed with Hyderabad location data (15+ areas)
- Generate 200 sample properties
- Create sample sellers and admin accounts

## Typical Usage Flow

1. **Start the app**: `python main.py`
2. **Choose option 1**: Start Property Search
3. **Answer questions**: Provide your preferences (budget, location, bedrooms, etc.)
4. **View recommendations**: See top 5 trending locations
5. **Generate visualizations**: Choose option 3
6. **Run statistics**: Choose option 4 for regression analysis

## Output

- **Database**: `real_estate.db` (SQLite file)
- **Visualizations**: `visualizations/` folder with PNG charts
- **Console output**: Recommendations and statistical summaries

## Troubleshooting

- **Import errors**: Make sure all packages are installed: `pip install -r requirements.txt`
- **Database errors**: Delete `real_estate.db` to reinitialize
- **Visualization errors**: Ensure matplotlib backend is available

