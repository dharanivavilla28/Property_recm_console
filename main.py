"""
Main console application for Real Estate Recommendation System
"""
from database import Database
from interview import Interview
from recommendation import RecommendationEngine
from visualizations import Visualizations
from statistical_analysis import StatisticalAnalysis
from data_importer import DataImporter
from login import login_interface, display_default_credentials
from datetime import datetime
import os

def display_menu(auth=None):
    """Display main menu based on user role"""
    print("\n" + "="*60)
    print("🏠 REAL ESTATE PROPERTY RECOMMENDATION SYSTEM")
    print("="*60)
    
    if auth and auth.is_logged_in():
        user = auth.get_current_user()
        role = user['role']
        
        print("\nMain Menu:")
        if role == 'buyer':
            print("1. Start Property Search (Interview & Recommendations)")
            print("2. View Location Trends & Statistics")
            print("3. View My Profile")
            print("4. Logout")
            print("5. Exit")
        elif role == 'seller':
            print("1. View My Properties")
            print("2. Add New Property")
            print("3. View Location Trends & Statistics")
            print("4. View My Profile")
            print("5. Logout")
            print("6. Exit")
        elif role == 'admin':
            print("1. View Database Summary")
            print("2. Generate All Visualizations")
            print("3. Run Statistical Analysis")
            print("4. Import Real-Time Dataset (CSV)")
            print("5. Export Database to CSV")
            print("6. Manage Users")
            print("7. Logout")
            print("8. Exit")
    else:
        print("\nMain Menu:")
        print("1. Start Property Search (Interview & Recommendations)")
        print("2. View Location Trends & Statistics")
        print("3. Generate All Visualizations")
        print("4. Run Statistical Analysis")
        print("5. View Database Summary")
        print("6. Import Real-Time Dataset (CSV)")
        print("7. Export Database to CSV")
        print("8. Exit")
    
    print("-"*60)

def display_recommendations(location_scores, buyer_preferences, recommendation_engine):
    """Display top 5 location recommendations"""
    print("\n" + "="*60)
    print("📍 TOP 5 TRENDING LOCATION RECOMMENDATIONS")
    print("="*60)
    
    for idx, loc in enumerate(location_scores, 1):
        print(f"\n{idx}. {loc['name']} ({loc['area']})")
        print(f"   📊 Recommendation Score: {loc['score']:.4f}")
        print(f"   🏘️  Available Properties: {loc['property_count']}")
        print(f"   💰 Average Price: ₹{loc['avg_price']:,.0f}")
        print(f"   📐 Average Price/Sqft: ₹{loc['avg_price_per_sqft']:,.0f}")
        print(f"   🛏️  Avg Bedrooms: {loc['avg_bedrooms']:.1f}")
        print(f"   🚿 Avg Bathrooms: {loc['avg_bathrooms']:.1f}")
        print(f"   ⭐ Popularity: {loc['popularity']:.2f}")
        
        # Show sample properties
        properties = recommendation_engine.get_recommended_properties(
            loc['location_id'], buyer_preferences, limit=3
        )
        if properties:
            print(f"\n   📋 Sample Properties:")
            for prop in properties[:3]:
                print(f"      • {prop['title']}")
                print(f"        ₹{prop['price']:,.0f} | {prop['area_sqft']:.0f} sqft | "
                      f"{prop['bedrooms']}B/{prop['bathrooms']}B")
    
    print("\n" + "="*60)

def view_database_summary(db):
    """Display database summary statistics"""
    conn = db.connect()
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("📊 DATABASE SUMMARY")
    print("="*60)
    
    # Count statistics
    tables = ['locations', 'properties', 'buyers', 'sellers', 'property_reviews', 'admins']
    for table in tables:
        cursor.execute(f'SELECT COUNT(*) FROM {table}')
        count = cursor.fetchone()[0]
        print(f"   {table.capitalize()}: {count} records")
    
    # Property statistics
    cursor.execute('''
        SELECT 
            COUNT(*) as total,
            AVG(price) as avg_price,
            MIN(price) as min_price,
            MAX(price) as max_price,
            AVG(price_per_sqft) as avg_pps
        FROM properties
    ''')
    stats = cursor.fetchone()
    
    print(f"\n   Property Statistics:")
    print(f"      Total Properties: {stats['total']}")
    print(f"      Average Price: ₹{stats['avg_price']:,.0f}")
    print(f"      Price Range: ₹{stats['min_price']:,.0f} - ₹{stats['max_price']:,.0f}")
    print(f"      Avg Price/Sqft: ₹{stats['avg_pps']:,.0f}")
    
    # Location statistics
    cursor.execute('SELECT COUNT(DISTINCT location_id) FROM properties')
    loc_count = cursor.fetchone()[0]
    print(f"\n   Locations with Properties: {loc_count}")
    
    db.close()
    print("="*60)

def main():
    """Main application entry point"""
    # Initialize database
    db = Database()
    
    # Check if database exists, if not initialize it
    if not os.path.exists(db.db_name):
        print("\n🔧 Initializing database...")
        db.initialize()
        display_default_credentials()
    else:
        db.connect()
        db.close()
        print(f"\n✓ Database '{db.db_name}' found and ready")
        # Migrate if needed (add password fields to existing tables)
        print("\n🔧 Checking database migration...")
        db.migrate_database()
    
    # Login interface
    auth = login_interface(db)
    if not auth:
        return  # User chose to exit
    
    # Display welcome message based on role
    user = auth.get_current_user()
    print("\n" + "="*60)
    print(f"🏠 Welcome, {user.get('name', user.get('username', 'User'))}!")
    print(f"   Role: {user['role'].upper()}")
    print("="*60)
    
    while True:
        display_menu(auth)
        user = auth.get_current_user()
        role = user['role'] if user else 'guest'
        
        if role == 'buyer':
            choice = input("\nEnter your choice (1-5): ").strip()
        elif role == 'seller':
            choice = input("\nEnter your choice (1-6): ").strip()
        elif role == 'admin':
            choice = input("\nEnter your choice (1-8): ").strip()
        else:
            choice = input("\nEnter your choice (1-8): ").strip()
        
        # Role-based menu handling
        if role == 'buyer':
            if choice == '1':
                # Interview and recommendations
                interview = Interview(db)
                buyer_preferences = interview.conduct_interview()
                
                # Save buyer profile (use logged in buyer ID)
                buyer_id = user['id']
                interview.responses['name'] = user['name']
                interview.responses['email'] = user['email']
                interview.save_buyer_profile()
                print(f"\n✓ Your profile has been updated (ID: {buyer_id})")
                
                # Get recommendations
                print("\n🔍 Analyzing locations and generating recommendations...")
                recommendation_engine = RecommendationEngine(db)
                location_scores = recommendation_engine.calculate_location_scores(buyer_preferences)
                
                if location_scores:
                    display_recommendations(location_scores, buyer_preferences, recommendation_engine)
                else:
                    print("\n⚠️  No matching properties found. Try adjusting your criteria.")
                
                input("\nPress Enter to continue...")
            
            elif choice == '2':
                # View location trends
                print("\n📈 Generating location trends...")
                viz = Visualizations(db)
                viz.plot_location_trends()
                print("\n✓ Location trends visualization generated!")
                input("\nPress Enter to continue...")
            
            elif choice == '3':
                # View profile
                print(f"\n📋 Your Profile:")
                print(f"   Name: {user['name']}")
                print(f"   Email: {user['email']}")
                print(f"   Role: Buyer")
                input("\nPress Enter to continue...")
            
            elif choice == '4':
                # Logout
                auth.logout()
                print("\n✓ Logged out successfully!")
                auth = login_interface(db)
                if not auth:
                    return
            
            elif choice == '5':
                print("\n👋 Thank you for using Real Estate Recommendation System!")
                break
            
            else:
                print("\n⚠️  Invalid choice.")
                input("\nPress Enter to continue...")
        
        elif role == 'seller':
            if choice == '1':
                # View my properties
                conn = db.connect()
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT p.*, l.name as location_name 
                    FROM properties p
                    JOIN locations l ON p.location_id = l.location_id
                    WHERE p.seller_id = ?
                ''', (user['id'],))
                properties = cursor.fetchall()
                db.close()
                
                print(f"\n📋 Your Properties ({len(properties)}):")
                for prop in properties:
                    print(f"   • {prop['title']} - ₹{prop['price']:,.0f} - {prop['location_name']}")
                input("\nPress Enter to continue...")
            
            elif choice == '2':
                print("\n⚠️  Add Property feature coming soon!")
                input("\nPress Enter to continue...")
            
            elif choice == '3':
                print("\n📈 Generating location trends...")
                viz = Visualizations(db)
                viz.plot_location_trends()
                print("\n✓ Location trends visualization generated!")
                input("\nPress Enter to continue...")
            
            elif choice == '4':
                print(f"\n📋 Your Profile:")
                print(f"   Name: {user['name']}")
                print(f"   Email: {user['email']}")
                print(f"   Role: Seller")
                input("\nPress Enter to continue...")
            
            elif choice == '5':
                auth.logout()
                print("\n✓ Logged out successfully!")
                auth = login_interface(db)
                if not auth:
                    return
            
            elif choice == '6':
                print("\n👋 Thank you for using Real Estate Recommendation System!")
                break
            
            else:
                print("\n⚠️  Invalid choice.")
                input("\nPress Enter to continue...")
        
        elif role == 'admin':
            if choice == '1':
                view_database_summary(db)
                input("\nPress Enter to continue...")
            
            elif choice == '2':
                viz = Visualizations(db)
                viz.generate_all_visualizations()
                print(f"\n✓ All visualizations saved to '{viz.output_dir}' directory")
                input("\nPress Enter to continue...")
            
            elif choice == '3':
                stats_analysis = StatisticalAnalysis(db)
                results = stats_analysis.run_full_analysis()
                print("\n✓ Statistical analysis complete!")
                input("\nPress Enter to continue...")
            
            elif choice == '4':
                print("\n📊 Import Real-Time Dataset")
                print("-"*60)
                importer = DataImporter(db)
                
                print("\nWhat would you like to import?")
                print("1. Locations from CSV")
                print("2. Properties from CSV")
                print("3. Create CSV templates")
                print("4. Back to main menu")
                
                import_choice = input("\nEnter choice (1-4): ").strip()
                
                if import_choice == '1':
                    csv_file = input("Enter path to locations CSV file: ").strip()
                    if os.path.exists(csv_file):
                        importer.import_locations_from_csv(csv_file)
                    else:
                        print(f"❌ File not found: {csv_file}")
                
                elif import_choice == '2':
                    csv_file = input("Enter path to properties CSV file: ").strip()
                    if os.path.exists(csv_file):
                        importer.import_properties_from_csv(csv_file)
                    else:
                        print(f"❌ File not found: {csv_file}")
                
                elif import_choice == '3':
                    importer.create_sample_csv_templates()
                    print("\n✓ Templates created in 'csv_templates/' directory!")
                    print("   Edit these files with your real data and import them.")
                
                input("\nPress Enter to continue...")
            
            elif choice == '5':
                print("\n📤 Export Database to CSV")
                print("-"*60)
                importer = DataImporter(db)
                
                table = input("Enter table name (locations/properties/buyers/sellers): ").strip()
                output_file = input("Enter output CSV filename (or press Enter for default): ").strip()
                
                if not output_file:
                    output_file = f"{table}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                elif not output_file.endswith('.csv'):
                    output_file += '.csv'
                
                importer.export_to_csv(table, output_file)
                input("\nPress Enter to continue...")
            
            elif choice == '6':
                print("\n⚠️  User management feature coming soon!")
                input("\nPress Enter to continue...")
            
            elif choice == '7':
                auth.logout()
                print("\n✓ Logged out successfully!")
                auth = login_interface(db)
                if not auth:
                    return
            
            elif choice == '8':
                print("\n👋 Thank you for using Real Estate Recommendation System!")
                break
            
            else:
                print("\n⚠️  Invalid choice.")
                input("\nPress Enter to continue...")
        
        else:
            # Guest/Default menu (original functionality)
            if choice == '1':
                # Interview and recommendations
                interview = Interview(db)
                buyer_preferences = interview.conduct_interview()
                
                # Save buyer profile
                buyer_id = interview.save_buyer_profile()
                print(f"\n✓ Your profile has been saved (ID: {buyer_id})")
                
                # Get recommendations
                print("\n🔍 Analyzing locations and generating recommendations...")
                recommendation_engine = RecommendationEngine(db)
                location_scores = recommendation_engine.calculate_location_scores(buyer_preferences)
                
                if location_scores:
                    display_recommendations(location_scores, buyer_preferences, recommendation_engine)
                else:
                    print("\n⚠️  No matching properties found. Try adjusting your criteria.")
                
                input("\nPress Enter to continue...")
        
            elif choice == '2':
                # View location trends
                print("\n📈 Generating location trends...")
                viz = Visualizations(db)
                viz.plot_location_trends()
                print("\n✓ Location trends visualization generated!")
                input("\nPress Enter to continue...")
            
            elif choice == '3':
                # Generate all visualizations
                viz = Visualizations(db)
                viz.generate_all_visualizations()
                print(f"\n✓ All visualizations saved to '{viz.output_dir}' directory")
                input("\nPress Enter to continue...")
            
            elif choice == '4':
                # Statistical analysis
                stats_analysis = StatisticalAnalysis(db)
                results = stats_analysis.run_full_analysis()
                print("\n✓ Statistical analysis complete!")
                input("\nPress Enter to continue...")
            
            elif choice == '5':
                # Database summary
                view_database_summary(db)
                input("\nPress Enter to continue...")
            
            elif choice == '6':
                # Import real-time dataset
                print("\n📊 Import Real-Time Dataset")
                print("-"*60)
                importer = DataImporter(db)
                
                print("\nWhat would you like to import?")
                print("1. Locations from CSV")
                print("2. Properties from CSV")
                print("3. Create CSV templates")
                print("4. Back to main menu")
                
                import_choice = input("\nEnter choice (1-4): ").strip()
                
                if import_choice == '1':
                    csv_file = input("Enter path to locations CSV file: ").strip()
                    if os.path.exists(csv_file):
                        importer.import_locations_from_csv(csv_file)
                    else:
                        print(f"❌ File not found: {csv_file}")
                
                elif import_choice == '2':
                    csv_file = input("Enter path to properties CSV file: ").strip()
                    if os.path.exists(csv_file):
                        importer.import_properties_from_csv(csv_file)
                    else:
                        print(f"❌ File not found: {csv_file}")
                
                elif import_choice == '3':
                    importer.create_sample_csv_templates()
                    print("\n✓ Templates created in 'csv_templates/' directory!")
                    print("   Edit these files with your real data and import them.")
                
                input("\nPress Enter to continue...")
            
            elif choice == '7':
                # Export database to CSV
                print("\n📤 Export Database to CSV")
                print("-"*60)
                importer = DataImporter(db)
                
                table = input("Enter table name (locations/properties/buyers/sellers): ").strip()
                output_file = input("Enter output CSV filename (or press Enter for default): ").strip()
                
                if not output_file:
                    output_file = f"{table}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                elif not output_file.endswith('.csv'):
                    output_file += '.csv'
                
                importer.export_to_csv(table, output_file)
                input("\nPress Enter to continue...")
            
            elif choice == '8':
                print("\n👋 Thank you for using Real Estate Recommendation System!")
                print("   Goodbye!")
                break
            
            else:
                print("\n⚠️  Invalid choice. Please enter a number between 1-8.")
                input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()

