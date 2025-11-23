"""
Visualization module for real estate data analysis
"""
from database import Database
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
import os

class Visualizations:
    def __init__(self, db):
        self.db = db
        self.output_dir = 'visualizations'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 8)
    
    def get_properties_dataframe(self):
        """Get properties data as pandas DataFrame"""
        conn = self.db.connect()
        query = '''
            SELECT p.*, l.name as location_name, l.area, l.avg_price_per_sqft as loc_avg_price
            FROM properties p
            JOIN locations l ON p.location_id = l.location_id
        '''
        df = pd.read_sql_query(query, conn)
        self.db.close()
        return df
    
    def plot_price_distribution(self):
        """Create price distribution charts"""
        df = self.get_properties_dataframe()
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Overall price distribution
        axes[0, 0].hist(df['price'], bins=30, edgecolor='black', alpha=0.7, color='skyblue')
        axes[0, 0].set_title('Overall Price Distribution', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Price (₹)', fontsize=12)
        axes[0, 0].set_ylabel('Frequency', fontsize=12)
        axes[0, 0].grid(True, alpha=0.3)
        
        # Price distribution by property type
        property_types = df['property_type'].unique()
        for prop_type in property_types:
            subset = df[df['property_type'] == prop_type]
            axes[0, 1].hist(subset['price'], bins=20, alpha=0.6, label=prop_type)
        axes[0, 1].set_title('Price Distribution by Property Type', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Price (₹)', fontsize=12)
        axes[0, 1].set_ylabel('Frequency', fontsize=12)
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # Price per sqft distribution
        axes[1, 0].hist(df['price_per_sqft'], bins=30, edgecolor='black', alpha=0.7, color='lightgreen')
        axes[1, 0].set_title('Price per Sqft Distribution', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Price per Sqft (₹)', fontsize=12)
        axes[1, 0].set_ylabel('Frequency', fontsize=12)
        axes[1, 0].grid(True, alpha=0.3)
        
        # Box plot by property type
        df.boxplot(column='price', by='property_type', ax=axes[1, 1])
        axes[1, 1].set_title('Price Distribution by Property Type (Box Plot)', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Property Type', fontsize=12)
        axes[1, 1].set_ylabel('Price (₹)', fontsize=12)
        axes[1, 1].grid(True, alpha=0.3)
        plt.setp(axes[1, 1].xaxis.get_majorticklabels(), rotation=45)
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'price_distribution.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Price distribution chart saved: {filepath}")
        plt.close()
    
    def plot_location_trends(self):
        """Create location trend plots"""
        df = self.get_properties_dataframe()
        
        # Top 10 locations by property count
        location_stats = df.groupby('location_name').agg({
            'price': ['mean', 'count'],
            'price_per_sqft': 'mean'
        }).reset_index()
        location_stats.columns = ['location', 'avg_price', 'property_count', 'avg_price_per_sqft']
        location_stats = location_stats.sort_values('property_count', ascending=False).head(10)
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Property count by location
        axes[0, 0].barh(location_stats['location'], location_stats['property_count'], color='steelblue')
        axes[0, 0].set_title('Property Count by Location (Top 10)', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Number of Properties', fontsize=12)
        axes[0, 0].grid(True, alpha=0.3, axis='x')
        
        # Average price by location
        location_price = df.groupby('location_name')['price'].mean().sort_values(ascending=False).head(10)
        axes[0, 1].barh(location_price.index, location_price.values, color='coral')
        axes[0, 1].set_title('Average Price by Location (Top 10)', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Average Price (₹)', fontsize=12)
        axes[0, 1].grid(True, alpha=0.3, axis='x')
        
        # Average price per sqft by location
        location_pps = df.groupby('location_name')['price_per_sqft'].mean().sort_values(ascending=False).head(10)
        axes[1, 0].barh(location_pps.index, location_pps.values, color='mediumseagreen')
        axes[1, 0].set_title('Average Price per Sqft by Location (Top 10)', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Price per Sqft (₹)', fontsize=12)
        axes[1, 0].grid(True, alpha=0.3, axis='x')
        
        # Scatter: Price vs Area by Location
        top_locations = location_stats['location'].head(5).tolist()
        for loc in top_locations:
            subset = df[df['location_name'] == loc]
            axes[1, 1].scatter(subset['area_sqft'], subset['price'], alpha=0.6, label=loc, s=50)
        axes[1, 1].set_title('Price vs Area by Top Locations', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Area (Sqft)', fontsize=12)
        axes[1, 1].set_ylabel('Price (₹)', fontsize=12)
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'location_trends.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Location trends chart saved: {filepath}")
        plt.close()
    
    def plot_correlation_matrix(self):
        """Create correlation matrix heatmap"""
        df = self.get_properties_dataframe()
        
        # Select numeric columns for correlation
        numeric_cols = ['price', 'price_per_sqft', 'area_sqft', 'bedrooms', 
                       'bathrooms', 'year_built', 'parking_spaces']
        corr_df = df[numeric_cols].corr()
        
        plt.figure(figsize=(12, 10))
        mask = np.triu(np.ones_like(corr_df, dtype=bool))  # Mask upper triangle
        sns.heatmap(corr_df, mask=mask, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Correlation Matrix: Property Features', fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, 'correlation_matrix.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Correlation matrix saved: {filepath}")
        plt.close()
    
    def plot_line_charts(self):
        """Create line charts for trends over time"""
        df = self.get_properties_dataframe()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Price trend by year built
        year_price = df.groupby('year_built')['price'].mean().sort_index()
        axes[0, 0].plot(year_price.index, year_price.values, marker='o', linewidth=2, markersize=6, color='steelblue')
        axes[0, 0].set_title('Average Price Trend by Year Built', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Year Built', fontsize=12)
        axes[0, 0].set_ylabel('Average Price (₹)', fontsize=12)
        axes[0, 0].grid(True, alpha=0.3)
        
        # Price per sqft trend by year
        year_pps = df.groupby('year_built')['price_per_sqft'].mean().sort_index()
        axes[0, 1].plot(year_pps.index, year_pps.values, marker='s', linewidth=2, markersize=6, color='coral')
        axes[0, 1].set_title('Average Price per Sqft Trend by Year', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Year Built', fontsize=12)
        axes[0, 1].set_ylabel('Price per Sqft (₹)', fontsize=12)
        axes[0, 1].grid(True, alpha=0.3)
        
        # Property count by bedrooms
        bedroom_count = df.groupby('bedrooms')['property_id'].count()
        axes[1, 0].plot(bedroom_count.index, bedroom_count.values, marker='^', linewidth=2, markersize=8, color='green')
        axes[1, 0].set_title('Property Count by Number of Bedrooms', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Number of Bedrooms', fontsize=12)
        axes[1, 0].set_ylabel('Number of Properties', fontsize=12)
        axes[1, 0].grid(True, alpha=0.3)
        
        # Average area by property type
        type_area = df.groupby('property_type')['area_sqft'].mean().sort_values(ascending=False)
        axes[1, 1].plot(range(len(type_area)), type_area.values, marker='d', linewidth=2, markersize=8, color='purple')
        axes[1, 1].set_xticks(range(len(type_area)))
        axes[1, 1].set_xticklabels(type_area.index, rotation=45, ha='right')
        axes[1, 1].set_title('Average Area by Property Type', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Property Type', fontsize=12)
        axes[1, 1].set_ylabel('Average Area (Sqft)', fontsize=12)
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'line_charts.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Line charts saved: {filepath}")
        plt.close()
    
    def plot_bar_charts(self):
        """Create bar charts for categorical data"""
        df = self.get_properties_dataframe()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Property count by type (vertical bar)
        prop_type_count = df['property_type'].value_counts()
        axes[0, 0].bar(prop_type_count.index, prop_type_count.values, color=['steelblue', 'coral', 'lightgreen', 'gold', 'plum'], edgecolor='black')
        axes[0, 0].set_title('Property Count by Type', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Property Type', fontsize=12)
        axes[0, 0].set_ylabel('Count', fontsize=12)
        axes[0, 0].grid(True, alpha=0.3, axis='y')
        plt.setp(axes[0, 0].xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Average price by property type (horizontal bar)
        prop_type_price = df.groupby('property_type')['price'].mean().sort_values()
        axes[0, 1].barh(prop_type_price.index, prop_type_price.values, color='teal', edgecolor='black')
        axes[0, 1].set_title('Average Price by Property Type', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Average Price (₹)', fontsize=12)
        axes[0, 1].set_ylabel('Property Type', fontsize=12)
        axes[0, 1].grid(True, alpha=0.3, axis='x')
        
        # Property count by bedrooms
        bedroom_count = df['bedrooms'].value_counts().sort_index()
        colors = plt.cm.viridis(np.linspace(0, 1, len(bedroom_count)))
        axes[1, 0].bar(bedroom_count.index.astype(str), bedroom_count.values, color=colors, edgecolor='black')
        axes[1, 0].set_title('Property Distribution by Bedrooms', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Number of Bedrooms', fontsize=12)
        axes[1, 0].set_ylabel('Count', fontsize=12)
        axes[1, 0].grid(True, alpha=0.3, axis='y')
        
        # Top 10 locations by property count
        top_locations = df['location_name'].value_counts().head(10)
        axes[1, 1].barh(top_locations.index, top_locations.values, color='orange', edgecolor='black')
        axes[1, 1].set_title('Top 10 Locations by Property Count', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Number of Properties', fontsize=12)
        axes[1, 1].set_ylabel('Location', fontsize=12)
        axes[1, 1].grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'bar_charts.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Bar charts saved: {filepath}")
        plt.close()
    
    def plot_histograms(self):
        """Create histograms for numerical distributions"""
        df = self.get_properties_dataframe()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Price distribution histogram
        axes[0, 0].hist(df['price'], bins=30, edgecolor='black', alpha=0.7, color='skyblue')
        axes[0, 0].set_title('Price Distribution Histogram', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Price (₹)', fontsize=12)
        axes[0, 0].set_ylabel('Frequency', fontsize=12)
        axes[0, 0].grid(True, alpha=0.3, axis='y')
        
        # Area distribution histogram
        axes[0, 1].hist(df['area_sqft'], bins=30, edgecolor='black', alpha=0.7, color='lightcoral')
        axes[0, 1].set_title('Area Distribution Histogram', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Area (Sqft)', fontsize=12)
        axes[0, 1].set_ylabel('Frequency', fontsize=12)
        axes[0, 1].grid(True, alpha=0.3, axis='y')
        
        # Price per sqft distribution
        axes[1, 0].hist(df['price_per_sqft'], bins=30, edgecolor='black', alpha=0.7, color='lightgreen')
        axes[1, 0].set_title('Price per Sqft Distribution', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Price per Sqft (₹)', fontsize=12)
        axes[1, 0].set_ylabel('Frequency', fontsize=12)
        axes[1, 0].grid(True, alpha=0.3, axis='y')
        
        # Year built distribution
        axes[1, 1].hist(df['year_built'], bins=15, edgecolor='black', alpha=0.7, color='plum')
        axes[1, 1].set_title('Year Built Distribution', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Year Built', fontsize=12)
        axes[1, 1].set_ylabel('Frequency', fontsize=12)
        axes[1, 1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'histograms.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Histograms saved: {filepath}")
        plt.close()
    
    def plot_pie_charts(self):
        """Create pie charts for categorical distributions"""
        df = self.get_properties_dataframe()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Property type distribution
        prop_type_count = df['property_type'].value_counts()
        colors1 = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        axes[0, 0].pie(prop_type_count.values, labels=prop_type_count.index, autopct='%1.1f%%', 
                      startangle=90, colors=colors1[:len(prop_type_count)], textprops={'fontsize': 10})
        axes[0, 0].set_title('Property Type Distribution', fontsize=14, fontweight='bold')
        
        # Bedrooms distribution
        bedroom_count = df['bedrooms'].value_counts().sort_index()
        colors2 = plt.cm.Set3(np.linspace(0, 1, len(bedroom_count)))
        axes[0, 1].pie(bedroom_count.values, labels=[f'{x} BHK' for x in bedroom_count.index], 
                      autopct='%1.1f%%', startangle=90, colors=colors2, textprops={'fontsize': 10})
        axes[0, 1].set_title('Bedrooms Distribution', fontsize=14, fontweight='bold')
        
        # Top 5 locations by count
        top_locations = df['location_name'].value_counts().head(5)
        colors3 = plt.cm.Pastel1(np.linspace(0, 1, len(top_locations)))
        axes[1, 0].pie(top_locations.values, labels=top_locations.index, autopct='%1.1f%%', 
                      startangle=90, colors=colors3, textprops={'fontsize': 9})
        axes[1, 0].set_title('Top 5 Locations Distribution', fontsize=14, fontweight='bold')
        
        # Parking spaces distribution
        parking_count = df['parking_spaces'].value_counts().sort_index()
        colors4 = plt.cm.Accent(np.linspace(0, 1, len(parking_count)))
        axes[1, 1].pie(parking_count.values, labels=[f'{x} Parking' for x in parking_count.index], 
                      autopct='%1.1f%%', startangle=90, colors=colors4, textprops={'fontsize': 10})
        axes[1, 1].set_title('Parking Spaces Distribution', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'pie_charts.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Pie charts saved: {filepath}")
        plt.close()
    
    def plot_heatmaps(self):
        """Create heatmaps for correlation and relationships"""
        df = self.get_properties_dataframe()
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Correlation heatmap (already exists but enhanced)
        numeric_cols = ['price', 'price_per_sqft', 'area_sqft', 'bedrooms', 
                       'bathrooms', 'year_built', 'parking_spaces']
        corr_df = df[numeric_cols].corr()
        sns.heatmap(corr_df, annot=True, fmt='.2f', cmap='coolwarm', center=0, 
                   square=True, linewidths=1, cbar_kws={"shrink": 0.8}, ax=axes[0, 0])
        axes[0, 0].set_title('Feature Correlation Heatmap', fontsize=14, fontweight='bold')
        
        # Price by property type and bedrooms (pivot heatmap)
        pivot_data = df.pivot_table(values='price', index='property_type', 
                                   columns='bedrooms', aggfunc='mean')
        sns.heatmap(pivot_data, annot=True, fmt='.0f', cmap='YlOrRd', 
                   linewidths=0.5, cbar_kws={"shrink": 0.8}, ax=axes[0, 1])
        axes[0, 1].set_title('Average Price: Property Type vs Bedrooms', fontsize=14, fontweight='bold')
        axes[0, 1].set_xlabel('Bedrooms', fontsize=12)
        axes[0, 1].set_ylabel('Property Type', fontsize=12)
        
        # Price per sqft by location and property type (top locations)
        top_locs = df['location_name'].value_counts().head(8).index
        df_top = df[df['location_name'].isin(top_locs)]
        pivot_pps = df_top.pivot_table(values='price_per_sqft', index='location_name', 
                                      columns='property_type', aggfunc='mean')
        sns.heatmap(pivot_pps, annot=True, fmt='.0f', cmap='viridis', 
                   linewidths=0.5, cbar_kws={"shrink": 0.8}, ax=axes[1, 0])
        axes[1, 0].set_title('Price/Sqft: Location vs Property Type', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Property Type', fontsize=12)
        axes[1, 0].set_ylabel('Location', fontsize=12)
        plt.setp(axes[1, 0].xaxis.get_majorticklabels(), rotation=45, ha='right')
        plt.setp(axes[1, 0].yaxis.get_majorticklabels(), rotation=0)
        
        # Area by bedrooms and bathrooms
        pivot_area = df.pivot_table(values='area_sqft', index='bedrooms', 
                                   columns='bathrooms', aggfunc='mean')
        sns.heatmap(pivot_area, annot=True, fmt='.0f', cmap='plasma', 
                   linewidths=0.5, cbar_kws={"shrink": 0.8}, ax=axes[1, 1])
        axes[1, 1].set_title('Average Area: Bedrooms vs Bathrooms', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Bathrooms', fontsize=12)
        axes[1, 1].set_ylabel('Bedrooms', fontsize=12)
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'heatmaps.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Heatmaps saved: {filepath}")
        plt.close()
    
    def generate_all_visualizations(self):
        """Generate all visualizations"""
        print("\n📊 Generating all visualizations...")
        self.plot_price_distribution()
        self.plot_location_trends()
        self.plot_correlation_matrix()
        self.plot_line_charts()
        self.plot_bar_charts()
        self.plot_histograms()
        self.plot_pie_charts()
        self.plot_heatmaps()
        print("✓ All visualizations generated successfully!")

