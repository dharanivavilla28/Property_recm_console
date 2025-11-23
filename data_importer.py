"""
Data importer for real-time datasets from CSV files
Supports importing real estate data for research purposes
"""
import csv
import sqlite3
from database import Database
from datetime import datetime
import os

class DataImporter:
    def __init__(self, db):
        self.db = db
    
    def import_locations_from_csv(self, csv_file_path):
        """Import locations from CSV file
        
        Expected CSV format:
        name,area,city,pincode,latitude,longitude,avg_price_per_sqft,popularity_score
        Hitech City,Madhapur,Hyderabad,500081,17.4486,78.3908,6500,0.9
        """
        conn = self.db.connect()
        cursor = conn.cursor()
        
        imported_count = 0
        skipped_count = 0
        
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row in reader:
                    try:
                        cursor.execute('''
                            INSERT OR REPLACE INTO locations 
                            (name, area, city, pincode, latitude, longitude, 
                             avg_price_per_sqft, popularity_score)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            row.get('name', '').strip(),
                            row.get('area', '').strip(),
                            row.get('city', 'Hyderabad').strip(),
                            row.get('pincode', '').strip(),
                            float(row.get('latitude', 0)) if row.get('latitude') else None,
                            float(row.get('longitude', 0)) if row.get('longitude') else None,
                            float(row.get('avg_price_per_sqft', 0)) if row.get('avg_price_per_sqft') else None,
                            float(row.get('popularity_score', 0.5)) if row.get('popularity_score') else 0.5
                        ))
                        imported_count += 1
                    except Exception as e:
                        print(f"⚠️  Skipped row: {row.get('name', 'Unknown')} - {str(e)}")
                        skipped_count += 1
                        continue
            
            conn.commit()
            print(f"✓ Imported {imported_count} locations from {csv_file_path}")
            if skipped_count > 0:
                print(f"⚠️  Skipped {skipped_count} invalid rows")
        except FileNotFoundError:
            print(f"❌ File not found: {csv_file_path}")
        except Exception as e:
            print(f"❌ Error importing locations: {str(e)}")
        finally:
            self.db.close()
    
    def import_properties_from_csv(self, csv_file_path):
        """Import properties from CSV file
        
        Expected CSV format:
        seller_id,location_name,title,property_type,bedrooms,bathrooms,area_sqft,
        price,price_per_sqft,year_built,parking_spaces,status
        """
        conn = self.db.connect()
        cursor = conn.cursor()
        
        imported_count = 0
        skipped_count = 0
        
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row in reader:
                    try:
                        # Get location_id from location name
                        location_name = row.get('location_name', '').strip()
                        cursor.execute('SELECT location_id FROM locations WHERE name = ?', (location_name,))
                        location_result = cursor.fetchone()
                        
                        if not location_result:
                            print(f"⚠️  Location '{location_name}' not found, skipping property")
                            skipped_count += 1
                            continue
                        
                        location_id = location_result[0]
                        
                        # Get or create seller
                        seller_id = row.get('seller_id', '').strip()
                        if not seller_id or not seller_id.isdigit():
                            # Use first seller if seller_id not provided
                            cursor.execute('SELECT seller_id FROM sellers LIMIT 1')
                            seller_result = cursor.fetchone()
                            seller_id = seller_result[0] if seller_result else 1
                        else:
                            seller_id = int(seller_id)
                        
                        # Calculate price_per_sqft if not provided
                        price = float(row.get('price', 0))
                        area_sqft = float(row.get('area_sqft', 0))
                        price_per_sqft = float(row.get('price_per_sqft', 0))
                        if price_per_sqft == 0 and area_sqft > 0:
                            price_per_sqft = price / area_sqft
                        
                        cursor.execute('''
                            INSERT INTO properties 
                            (seller_id, location_id, title, property_type, bedrooms, bathrooms,
                             area_sqft, price, price_per_sqft, year_built, parking_spaces, status)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            seller_id,
                            location_id,
                            row.get('title', 'Property').strip(),
                            row.get('property_type', 'Apartment').strip(),
                            int(row.get('bedrooms', 2)) if row.get('bedrooms') else 2,
                            int(row.get('bathrooms', 1)) if row.get('bathrooms') else 1,
                            area_sqft,
                            price,
                            price_per_sqft,
                            int(row.get('year_built', 2020)) if row.get('year_built') else 2020,
                            int(row.get('parking_spaces', 1)) if row.get('parking_spaces') else 1,
                            row.get('status', 'available').strip()
                        ))
                        imported_count += 1
                    except Exception as e:
                        print(f"⚠️  Skipped property: {row.get('title', 'Unknown')} - {str(e)}")
                        skipped_count += 1
                        continue
            
            conn.commit()
            print(f"✓ Imported {imported_count} properties from {csv_file_path}")
            if skipped_count > 0:
                print(f"⚠️  Skipped {skipped_count} invalid rows")
        except FileNotFoundError:
            print(f"❌ File not found: {csv_file_path}")
        except Exception as e:
            print(f"❌ Error importing properties: {str(e)}")
        finally:
            self.db.close()
    
    def export_to_csv(self, table_name, output_file):
        """Export database table to CSV file"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            cursor.execute(f'SELECT * FROM {table_name}')
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            
            with open(output_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                writer.writerows(rows)
            
            print(f"✓ Exported {len(rows)} rows from {table_name} to {output_file}")
        except Exception as e:
            print(f"❌ Error exporting data: {str(e)}")
        finally:
            self.db.close()
    
    def create_sample_csv_templates(self):
        """Create sample CSV templates for data import"""
        templates_dir = 'csv_templates'
        if not os.path.exists(templates_dir):
            os.makedirs(templates_dir)
        
        # Locations template
        locations_template = os.path.join(templates_dir, 'locations_template.csv')
        with open(locations_template, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['name', 'area', 'city', 'pincode', 'latitude', 'longitude', 
                           'avg_price_per_sqft', 'popularity_score'])
            writer.writerow(['Hitech City', 'Madhapur', 'Hyderabad', '500081', '17.4486', 
                           '78.3908', '6500', '0.9'])
            writer.writerow(['Gachibowli', 'Gachibowli', 'Hyderabad', '500032', '17.4225', 
                           '78.3494', '7200', '0.95'])
        
        # Properties template
        properties_template = os.path.join(templates_dir, 'properties_template.csv')
        with open(properties_template, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['seller_id', 'location_name', 'title', 'property_type', 'bedrooms', 
                           'bathrooms', 'area_sqft', 'price', 'price_per_sqft', 'year_built', 
                           'parking_spaces', 'status'])
            writer.writerow(['1', 'Hitech City', 'Luxury Apartment', 'Apartment', '3', '2', 
                           '1800', '11700000', '6500', '2020', '2', 'available'])
            writer.writerow(['1', 'Gachibowli', 'Modern Villa', 'Villa', '4', '3', '2500', 
                           '18000000', '7200', '2021', '3', 'available'])
        
        print(f"✓ Created CSV templates in {templates_dir}/")
        print(f"  - {locations_template}")
        print(f"  - {properties_template}")

