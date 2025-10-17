"""
Comprehensive test script to check for errors in the Nexus Event application
"""
from app import app, db
from models import Event, Guest, Booking
import sys

def test_routes():
    """Test all Flask routes"""
    print("\n=== Testing Flask Routes ===")
    with app.test_client() as client:
        routes_to_test = [
            ('/', 'GET', 'Dashboard'),
            ('/events', 'GET', 'Events List'),
            ('/events/create', 'GET', 'Create Event'),
            ('/guests', 'GET', 'Guests List'),
            ('/guests/create', 'GET', 'Create Guest'),
            ('/bookings', 'GET', 'Bookings List'),
            ('/bookings/create', 'GET', 'Create Booking'),
        ]
        
        errors = []
        for route, method, name in routes_to_test:
            try:
                response = client.get(route)
                if response.status_code == 200:
                    print(f"  ✓ {name} ({route})")
                else:
                    errors.append(f"{name} returned {response.status_code}")
                    print(f"  ⚠️  {name} returned status {response.status_code}")
            except Exception as e:
                errors.append(f"{name}: {str(e)}")
                print(f"  ❌ {name}: {str(e)}")
        
        return errors

def test_database():
    """Test database queries"""
    print("\n=== Testing Database Queries ===")
    errors = []
    
    with app.app_context():
        try:
            # Test Event queries
            events = Event.query.all()
            print(f"  ✓ Events query: {len(events)} records")
        except Exception as e:
            errors.append(f"Events query failed: {str(e)}")
            print(f"  ❌ Events query failed: {str(e)}")
        
        try:
            # Test Guest queries
            guests = Guest.query.all()
            print(f"  ✓ Guests query: {len(guests)} records")
        except Exception as e:
            errors.append(f"Guests query failed: {str(e)}")
            print(f"  ❌ Guests query failed: {str(e)}")
        
        try:
            # Test Booking queries
            bookings = Booking.query.all()
            print(f"  ✓ Bookings query: {len(bookings)} records")
        except Exception as e:
            errors.append(f"Bookings query failed: {str(e)}")
            print(f"  ❌ Bookings query failed: {str(e)}")
    
    return errors

def test_templates():
    """Test template rendering"""
    print("\n=== Testing Template Rendering ===")
    import os
    errors = []
    
    template_dir = 'templates'
    for root, dirs, files in os.walk(template_dir):
        for file in files:
            if file.endswith('.html'):
                try:
                    filepath = os.path.join(root, file)
                    with open(filepath, 'r') as f:
                        content = f.read()
                        # Check for common issues
                        if '{%' in content and content.count('{%') != content.count('%}'):
                            errors.append(f"{file}: Unmatched Jinja2 block tags")
                        elif '{{' in content and content.count('{{') != content.count('}}'):
                            errors.append(f"{file}: Unmatched Jinja2 expressions")
                        else:
                            print(f"  ✓ {os.path.relpath(filepath, template_dir)}")
                except Exception as e:
                    errors.append(f"{file}: {str(e)}")
                    print(f"  ❌ {file}: {str(e)}")
    
    return errors

def main():
    print("=" * 60)
    print("Nexus Event Management System - Error Check")
    print("=" * 60)
    
    all_errors = []
    
    # Run all tests
    all_errors.extend(test_database())
    all_errors.extend(test_templates())
    all_errors.extend(test_routes())
    
    # Summary
    print("\n" + "=" * 60)
    if all_errors:
        print(f"❌ Found {len(all_errors)} error(s):")
        for error in all_errors:
            print(f"  - {error}")
        sys.exit(1)
    else:
        print("✅ All checks passed! No errors found.")
        sys.exit(0)

if __name__ == '__main__':
    main()
