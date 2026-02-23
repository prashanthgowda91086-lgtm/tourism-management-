#!/usr/bin/env python
"""
Seed database with sample tour packages
"""
from supabase import create_client

SUPABASE_URL = "https://rrnwzehjjcmiolbtjjid.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJybnd6ZWhqamNtaW9sYnRqamlkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzE1NTk1NDIsImV4cCI6MjA4NzEzNTU0Mn0.IzTTZh7HM6S4seiUR8THpsRibpwWEnzvcZnFGfHq6is"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Sample packages with various column name combinations
packages = [
    {
        "id": 1,
        "name": "Paris Romance Tour",
        "price": 85000,
        "location": "Paris, France",
        "description": "Experience the magic of Paris with guided tours of the Eiffel Tower, Louvre Museum, and romantic Seine River cruises."
    },
    {
        "id": 2,
        "name": "Tokyo Adventure",
        "price": 95000,
        "location": "Tokyo, Japan",
        "description": "Discover the vibrant culture of Tokyo with visits to ancient temples, modern technology centers, and bustling street markets."
    },
    {
        "id": 3,
        "name": "Bali Escape",
        "price": 55000,
        "location": "Bali, Indonesia",
        "description": "Relax in tropical paradise with beach resorts, temple visits, and spa treatments."
    },
    {
        "id": 4,
        "name": "New York Metropolitan",
        "price": 75000,
        "location": "New York, USA",
        "description": "Experience the energy of NYC with Broadway shows, museum visits, and iconic landmarks."
    },
    {
        "id": 5,
        "name": "Swiss Alpine Trek",
        "price": 125000,
        "location": "Swiss Alps, Switzerland",
        "description": "Adventure through stunning mountain scenery with hiking and luxury resort stays."
    },
    {
        "id": 6,
        "name": "Dubai Luxury Experience",
        "price": 110000,
        "location": "Dubai, UAE",
        "description": "Indulge in luxury with desert safaris, shopping, and iconic skyscraper visits."
    },
    {
        "id": 7,
        "name": "Kerala Backwater Cruise",
        "price": 35000,
        "location": "Kerala, India",
        "description": "Cruise through serene backwaters on traditional houseboats with ayurveda treatments."
    },
    {
        "id": 8,
        "name": "Barcelona Beach & Culture",
        "price": 68000,
        "location": "Barcelona, Spain",
        "description": "Explore Sagrada Familia and Park Guell. Relax on beautiful beaches."
    }
]

print("Attempting to insert sample packages...")

# Try different approaches
for pkg in packages:
    try:
        # Try with lowercase column names first
        result = supabase.table("tbltourpackages").insert({
            "name": pkg["name"],
            "price": pkg["price"],
            "location": pkg["location"],
            "description": pkg["description"]
        }).execute()
        print(f"SUCCESS: Added {pkg['name']}")
    except Exception as e:
        error_msg = str(e)
        if "Could not find" in error_msg and "name" in error_msg:
            # Try with different column names
            try:
                result = supabase.table("tbltourpackages").insert({
                    "PackageName": pkg["name"],
                    "PackagePrice": pkg["price"],
                    "PackageLocation": pkg["location"],
                    "PackageDetails": pkg["description"]
                }).execute()
                print(f"SUCCESS: Added {pkg['name']} (with capitalized names)")
            except Exception as e2:
                print(f"FAILED: {pkg['name']} - {str(e2)}")
        else:
            print(f"FAILED: {pkg['name']} - {str(e)}")

# Check results
packages_check = supabase.table("tbltourpackages").select("*").execute()
print(f"\nTotal packages in database: {len(packages_check.data)}")
