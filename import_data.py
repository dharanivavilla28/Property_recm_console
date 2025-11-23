"""
Standalone script to import real-time datasets from CSV files
Use this to import your research data into the database
"""
from database import Database
from data_importer import DataImporter
import os
import sys

def main():
    print("="*60)
    print("📊 REAL ESTATE DATA IMPORTER")
    print("="*60)
    print("\nThis tool helps you import real-time datasets for research purposes.")
    print("\nOptions:")
    print("1. Import locations from CSV")
    print("2. Import properties from CSV")
    print("3. Create CSV templates")
    print("4. Export database to CSV")
    print("5. View current database statistics")
    print("6. Exit")
    
    db = Database()
    importer = DataImporter(db)
    
    # Ensure database exists
    if not os.path.exists(db.db_name):
        print("\n⚠️  Database not found. Initializing...")
        db.initialize()
    
    while True:
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            csv_file = input("Enter path to locations CSV file: ").strip()
            if os.path.exists(csv_file):
                importer.import_locations_from_csv(csv_file)
            else:
                print(f"❌ File not found: {csv_file}")
        
        elif choice == '2':
            csv_file = input("Enter path to properties CSV file: ").strip()
            if os.path.exists(csv_file):
                importer.import_properties_from_csv(csv_file)
            else:
                print(f"❌ File not found: {csv_file}")
        
        elif choice == '3':
            importer.create_sample_csv_templates()
            print("\n✓ Templates created! Edit these files with your real data and import them.")
        
        elif choice == '4':
            table = input("Enter table name to export (locations/properties/buyers): ").strip()
            output_file = input("Enter output CSV filename: ").strip()
            if not output_file.endswith('.csv'):
                output_file += '.csv'
            importer.export_to_csv(table, output_file)
        
        elif choice == '5':
            conn = db.connect()
            cursor = conn.cursor()
            
            print("\n📊 Database Statistics:")
            tables = ['locations', 'properties', 'buyers', 'sellers']
            for table in tables:
                cursor.execute(f'SELECT COUNT(*) FROM {table}')
                count = cursor.fetchone()[0]
                print(f"   {table.capitalize()}: {count} records")
            db.close()
        
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        
        else:
            print("⚠️  Invalid choice. Please enter 1-6.")

if __name__ == "__main__":
    main()

