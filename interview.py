"""
User interview system for collecting buyer preferences
"""
from database import Database
from datetime import datetime
import sqlite3

class Interview:
    def __init__(self, db):
        self.db = db
        self.responses = {}
    
    def conduct_interview(self):
        """Conduct interview with 7-8 questions"""
        print("\n" + "="*60)
        print("🏠 REAL ESTATE PROPERTY RECOMMENDATION SYSTEM")
        print("="*60)
        print("\nLet's find your perfect property! Please answer the following questions:\n")
        
        # Question 1: Budget
        print("1. What is your budget range?")
        print("   (e.g., 5000000-10000000 for 50L-1Cr, or 10000000-20000000 for 1Cr-2Cr)")
        budget_input = input("   Your budget (min-max): ").strip()
        try:
            if '-' in budget_input:
                budget_min, budget_max = map(float, budget_input.split('-'))
            else:
                budget_min = float(budget_input)
                budget_max = budget_min * 1.5
        except:
            budget_min = 5000000
            budget_max = 10000000
            print(f"   Using default budget: ₹{budget_min:,.0f} - ₹{budget_max:,.0f}")
        
        self.responses['budget_min'] = budget_min
        self.responses['budget_max'] = budget_max
        
        # Question 2: Preferred Location
        print("\n2. Do you have a preferred location? (Press Enter to skip)")
        preferred_location = input("   Preferred location: ").strip()
        self.responses['preferred_location'] = preferred_location if preferred_location else None
        
        # Question 3: Bedrooms
        print("\n3. How many bedrooms do you need?")
        print("   Options: 2, 3, 4, 5+")
        bedrooms = input("   Number of bedrooms: ").strip()
        try:
            bedrooms = int(bedrooms)
        except:
            bedrooms = 3
            print(f"   Using default: {bedrooms} bedrooms")
        self.responses['bedrooms'] = bedrooms
        
        # Question 4: Bathrooms
        print("\n4. How many bathrooms do you need?")
        print("   Options: 1, 2, 3, 4+")
        bathrooms = input("   Number of bathrooms: ").strip()
        try:
            bathrooms = int(bathrooms)
        except:
            bathrooms = 2
            print(f"   Using default: {bathrooms} bathrooms")
        self.responses['bathrooms'] = bathrooms
        
        # Question 5: Property Type
        print("\n5. What type of property are you looking for?")
        print("   Options: Apartment, Villa, Independent House, Plot, Penthouse")
        property_type = input("   Property type: ").strip()
        if not property_type or property_type not in ['Apartment', 'Villa', 'Independent House', 'Plot', 'Penthouse']:
            property_type = 'Apartment'
            print(f"   Using default: {property_type}")
        self.responses['property_type'] = property_type
        
        # Question 6: Must-haves
        print("\n6. What are your must-have features? (comma-separated)")
        print("   Examples: Swimming Pool, Gym, Security, Parking, Garden, Elevator")
        must_haves = input("   Must-haves: ").strip()
        self.responses['must_haves'] = must_haves if must_haves else None
        
        # Question 7: Commute Needs
        print("\n7. What are your commute needs?")
        print("   Examples: Near IT Park, Close to Metro, School nearby, Hospital access")
        commute_needs = input("   Commute needs: ").strip()
        self.responses['commute_needs'] = commute_needs if commute_needs else None
        
        # Question 8: Timeline
        print("\n8. What is your purchase timeline?")
        print("   Options: Immediate, 1-3 months, 3-6 months, 6-12 months, Flexible")
        timeline = input("   Timeline: ").strip()
        if not timeline:
            timeline = 'Flexible'
        self.responses['timeline'] = timeline
        
        # Collect buyer info
        print("\n" + "-"*60)
        print("Please provide your contact information:")
        name = input("   Your name: ").strip() or "Guest User"
        email = input("   Email: ").strip() or f"guest_{datetime.now().timestamp()}@example.com"
        phone = input("   Phone (optional): ").strip() or None
        
        self.responses['name'] = name
        self.responses['email'] = email
        self.responses['phone'] = phone
        
        return self.responses
    
    def save_buyer_profile(self):
        """Save buyer profile to database"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO buyers 
                (name, email, phone, budget_min, budget_max, preferred_location,
                 bedrooms_pref, bathrooms_pref, property_type_pref, must_haves,
                 commute_needs, timeline)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.responses['name'],
                self.responses['email'],
                self.responses.get('phone'),
                self.responses['budget_min'],
                self.responses['budget_max'],
                self.responses.get('preferred_location'),
                self.responses['bedrooms'],
                self.responses['bathrooms'],
                self.responses['property_type'],
                self.responses.get('must_haves'),
                self.responses.get('commute_needs'),
                self.responses['timeline']
            ))
            buyer_id = cursor.lastrowid
            conn.commit()
            return buyer_id
        except sqlite3.IntegrityError:
            # Email already exists, update instead
            cursor.execute('''
                UPDATE buyers SET
                    name = ?, phone = ?, budget_min = ?, budget_max = ?,
                    preferred_location = ?, bedrooms_pref = ?, bathrooms_pref = ?,
                    property_type_pref = ?, must_haves = ?, commute_needs = ?, timeline = ?
                WHERE email = ?
            ''', (
                self.responses['name'],
                self.responses.get('phone'),
                self.responses['budget_min'],
                self.responses['budget_max'],
                self.responses.get('preferred_location'),
                self.responses['bedrooms'],
                self.responses['bathrooms'],
                self.responses['property_type'],
                self.responses.get('must_haves'),
                self.responses.get('commute_needs'),
                self.responses['timeline'],
                self.responses['email']
            ))
            cursor.execute('SELECT buyer_id FROM buyers WHERE email = ?', (self.responses['email'],))
            buyer_id = cursor.fetchone()[0]
            conn.commit()
            return buyer_id
        finally:
            self.db.close()

