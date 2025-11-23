"""
Location recommendation system with weighted scoring
"""
from database import Database
import sqlite3

class RecommendationEngine:
    def __init__(self, db):
        self.db = db
    
    def calculate_location_scores(self, buyer_preferences):
        """Calculate weighted scores for each location based on buyer preferences"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        # Get all locations
        cursor.execute('SELECT * FROM locations')
        locations = cursor.fetchall()
        
        # Get properties for each location
        location_scores = []
        
        for loc in locations:
            location_id = loc['location_id']
            location_name = loc['name']
            
            # Get properties in this location matching criteria
            query = '''
                SELECT COUNT(*) as property_count,
                       AVG(price) as avg_price,
                       AVG(price_per_sqft) as avg_price_per_sqft,
                       AVG(bedrooms) as avg_bedrooms,
                       AVG(bathrooms) as avg_bathrooms
                FROM properties
                WHERE location_id = ? AND status = 'available'
            '''
            
            params = [location_id]
            
            # Add filters based on preferences
            if buyer_preferences.get('property_type'):
                query += ' AND property_type = ?'
                params.append(buyer_preferences['property_type'])
            
            if buyer_preferences.get('bedrooms'):
                query += ' AND bedrooms >= ?'
                params.append(buyer_preferences['bedrooms'] - 1)  # Allow one less
            
            if buyer_preferences.get('bathrooms'):
                query += ' AND bathrooms >= ?'
                params.append(buyer_preferences['bathrooms'] - 1)
            
            cursor.execute(query, params)
            stats = cursor.fetchone()
            
            if stats['property_count'] == 0:
                continue
            
            # Calculate weighted score
            score = 0.0
            weights = {
                'availability': 0.25,      # More properties = better
                'price_match': 0.30,       # Price within budget
                'popularity': 0.20,         # Location popularity
                'price_value': 0.15,       # Price per sqft value
                'preference_match': 0.10    # Matches preferred location
            }
            
            # Availability score (normalized to 0-1)
            max_properties = max([s['property_count'] for s in 
                                 [cursor.execute('SELECT COUNT(*) as property_count FROM properties WHERE location_id = ?', 
                                                (l['location_id'],)).fetchone() for l in locations]])
            availability_score = min(stats['property_count'] / max(max_properties, 1), 1.0)
            score += weights['availability'] * availability_score
            
            # Price match score
            budget_min = buyer_preferences.get('budget_min', 0)
            budget_max = buyer_preferences.get('budget_max', float('inf'))
            avg_price = stats['avg_price'] or 0
            
            if budget_min <= avg_price <= budget_max:
                price_match_score = 1.0
            elif avg_price < budget_min:
                price_match_score = 0.3  # Below budget (might be too cheap)
            else:
                # Above budget - calculate how much over
                over_ratio = (avg_price - budget_max) / budget_max
                price_match_score = max(0, 1 - over_ratio * 2)
            
            score += weights['price_match'] * price_match_score
            
            # Popularity score
            popularity_score = loc['popularity_score'] or 0
            score += weights['popularity'] * popularity_score
            
            # Price value score (lower price per sqft = better value, but not too low)
            avg_price_per_sqft = stats['avg_price_per_sqft'] or loc['avg_price_per_sqft']
            # Normalize: assume 3000-10000 range
            price_value_score = 1 - min((avg_price_per_sqft - 3000) / 7000, 1.0)
            price_value_score = max(0, price_value_score)
            score += weights['price_value'] * price_value_score
            
            # Preference match score
            preferred_location = buyer_preferences.get('preferred_location', '').lower()
            if preferred_location and preferred_location in location_name.lower():
                preference_score = 1.0
            else:
                preference_score = 0.5
            score += weights['preference_match'] * preference_score
            
            location_scores.append({
                'location_id': location_id,
                'name': location_name,
                'area': loc['area'],
                'score': score,
                'property_count': stats['property_count'],
                'avg_price': avg_price,
                'avg_price_per_sqft': avg_price_per_sqft,
                'avg_bedrooms': stats['avg_bedrooms'],
                'avg_bathrooms': stats['avg_bathrooms'],
                'popularity': popularity_score
            })
        
        self.db.close()
        
        # Sort by score and return top 5
        location_scores.sort(key=lambda x: x['score'], reverse=True)
        return location_scores[:5]
    
    def get_recommended_properties(self, location_id, buyer_preferences, limit=10):
        """Get recommended properties for a specific location"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        query = '''
            SELECT p.*, l.name as location_name, l.area
            FROM properties p
            JOIN locations l ON p.location_id = l.location_id
            WHERE p.location_id = ? AND p.status = 'available'
        '''
        
        params = [location_id]
        
        if buyer_preferences.get('property_type'):
            query += ' AND p.property_type = ?'
            params.append(buyer_preferences['property_type'])
        
        if buyer_preferences.get('bedrooms'):
            query += ' AND p.bedrooms >= ?'
            params.append(buyer_preferences['bedrooms'] - 1)
        
        if buyer_preferences.get('bathrooms'):
            query += ' AND p.bathrooms >= ?'
            params.append(buyer_preferences['bathrooms'] - 1)
        
        budget_min = buyer_preferences.get('budget_min', 0)
        budget_max = buyer_preferences.get('budget_max', float('inf'))
        query += ' AND p.price BETWEEN ? AND ?'
        params.extend([budget_min, budget_max])
        
        query += ' ORDER BY p.price_per_sqft ASC LIMIT ?'
        params.append(limit)
        
        cursor.execute(query, params)
        properties = cursor.fetchall()
        self.db.close()
        
        return properties

