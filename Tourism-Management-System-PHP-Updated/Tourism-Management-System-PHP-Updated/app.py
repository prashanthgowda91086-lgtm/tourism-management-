from fastapi import FastAPI, Request, Form, HTTPException, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from supabase import create_client, Client
from datetime import datetime
from typing import Optional
import json

app = FastAPI()

# Supabase setup
SUPABASE_URL ="https://rrnwzehjjcmiolbtjjid.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJybnd6ZWhqamNtaW9sYnRqamlkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzE1NTk1NDIsImV4cCI6MjA4NzEzNTU0Mn0.IzTTZh7HM6S4seiUR8THpsRibpwWEnzvcZnFGfHq6is"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Templates
templates = Jinja2Templates(directory="templates")

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Tourism Images Mapping
PACKAGE_IMAGES = {
    "paris": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&h=600&fit=crop",
    "tokyo": "https://images.unsplash.com/photo-1540959375944-7049f642e9a4?w=800&h=600&fit=crop",
    "bali": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800&h=600&fit=crop",
    "new york": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=800&h=600&fit=crop",
    "swiss": "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=800&h=600&fit=crop",
    "dubai": "https://images.unsplash.com/photo-1512453391351-aca07d146864?w=800&h=600&fit=crop",
    "kerala": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=800&h=600&fit=crop",
    "barcelona": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=800&h=600&fit=crop",
    "london": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=800&h=600&fit=crop",
    "greece": "https://images.unsplash.com/photo-1533105079780-92b9be482077?w=800&h=600&fit=crop",
    "maldives": "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=800&h=600&fit=crop",
    "thailand": "https://images.unsplash.com/photo-1552465011-b4e21bf6e79a?w=800&h=600&fit=crop",
}

PACKAGE_HERO_IMAGES = {
    "paris": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1200&h=800&fit=crop",
    "tokyo": "https://images.unsplash.com/photo-1540959375944-7049f642e9a4?w=1200&h=800&fit=crop",
    "bali": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200&h=800&fit=crop",
    "new york": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1200&h=800&fit=crop",
    "swiss": "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=1200&h=800&fit=crop",
    "dubai": "https://images.unsplash.com/photo-1512453391351-aca07d146864?w=1200&h=800&fit=crop",
    "kerala": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=1200&h=800&fit=crop",
    "barcelona": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=1200&h=800&fit=crop",
    "london": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200&h=800&fit=crop",
    "greece": "https://images.unsplash.com/photo-1533105079780-92b9be482077?w=1200&h=800&fit=crop",
    "maldives": "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=1200&h=800&fit=crop",
    "thailand": "https://images.unsplash.com/photo-1552465011-b4e21bf6e79a?w=1200&h=800&fit=crop",
}

def get_image_url(location: str):
    """Get suitable image URL based on package location"""
    location_lower = location.lower()
    for key, url in PACKAGE_IMAGES.items():
        if key in location_lower:
            return url
    # Default travel image if location not found
    return "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=800&h=600&fit=crop"

def get_hero_image_url(location: str):
    """Get suitable hero image URL based on package location"""
    location_lower = location.lower()
    for key, url in PACKAGE_HERO_IMAGES.items():
        if key in location_lower:
            return url
    # Default travel image if location not found
    return "https://images.unsplash.com/photo-1501442693257-7275eac17227?w=1200&h=800&fit=crop"

# Demo packages data (for testing when database is empty)
DEMO_PACKAGES = [
    {
        "id": 1,
        "PackageId": 1,
        "PackageName": "Paris Tour",
        "PackagePrice": 85000,
        "PackageLocation": "Paris, France",
        "PackageDetails": "Experience the magic of Paris with guided tours of the Eiffel Tower, Louvre Museum, and romantic Seine River cruises. Enjoy French cuisine and wine tasting.",
        "rating": 4.8,
        "reviews": 34,
        "image_url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1469022563149-aa64dbd37dae?w=800&h=400&fit=crop"
    },
    {
        "id": 2,
        "PackageId": 2,
        "PackageName": "Tokyo Adventure",
        "PackagePrice": 95000,
        "PackageLocation": "Tokyo, Japan",
        "PackageDetails": "Discover the vibrant culture of Tokyo with visits to ancient temples, modern technology centers, and bustling street markets. Experience traditional Japanese hospitality.",
        "rating": 4.7,
        "reviews": 28,
        "image_url": "https://images.unsplash.com/photo-1540959375944-7049f642e9a4?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=800&h=400&fit=crop"
    },
    {
        "id": 3,
        "PackageId": 3,
        "PackageName": "Bali Escape",
        "PackagePrice": 55000,
        "PackageLocation": "Bali, Indonesia",
        "PackageDetails": "Relax in tropical paradise with beach resorts, temple visits, and spa treatments. Explore rice terraces and enjoy water sports activities.",
        "rating": 4.9,
        "reviews": 42,
        "image_url": "https://images.unsplash.com/photo-1501156377163-f3340107be00?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&h=400&fit=crop"
    },
    {
        "id": 4,
        "PackageId": 4,
        "PackageName": "New York Metropolitan",
        "PackagePrice": 75000,
        "PackageLocation": "New York, USA",
        "PackageDetails": "Experience the energy of NYC with Broadway shows, museum visits, and iconic landmarks. Don't miss the Empire State Building and Central Park.",
        "rating": 4.6,
        "reviews": 31,
        "image_url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1518391846015-55a9cc003b25?w=800&h=400&fit=crop"
    },
    {
        "id": 5,
        "PackageId": 5,
        "PackageName": "Swiss Alpine Trek",
        "PackagePrice": 125000,
        "PackageLocation": "Swiss Alps, Switzerland",
        "PackageDetails": "Adventure through stunning mountain scenery with hiking, cable car rides, and luxury resort stays. Visit charming villages and pristine lakes.",
        "rating": 4.9,
        "reviews": 25,
        "image_url": "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&h=400&fit=crop"
    },
    {
        "id": 6,
        "PackageId": 6,
        "PackageName": "Dubai Luxury Experience",
        "PackagePrice": 110000,
        "PackageLocation": "Dubai, UAE",
        "PackageDetails": "Indulge in luxury with desert safaris, shopping in world-class malls, beach clubs, and iconic skyscraper visits. Experience Arabian hospitality.",
        "rating": 4.7,
        "reviews": 38,
        "image_url": "https://images.unsplash.com/photo-1512453391351-aca07d146864?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1512566584825-2fb49cf0c89a?w=800&h=400&fit=crop"
    },
    {
        "id": 7,
        "PackageId": 7,
        "PackageName": "Kerala Backwater Cruise",
        "PackagePrice": 35000,
        "PackageLocation": "Kerala, India",
        "PackageDetails": "Cruise through serene backwaters on traditional houseboats. Enjoy ayurveda treatments, coconut plantations, and fresh seafood.",
        "rating": 4.8,
        "reviews": 45,
        "image_url": "https://images.unsplash.com/photo-1537225228614-b4fad34a0b60?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1569163139394-de4798aa62b4?w=800&h=400&fit=crop"
    },
    {
        "id": 8,
        "PackageId": 8,
        "PackageName": "Barcelona Beach & Culture",
        "PackagePrice": 68000,
        "PackageLocation": "Barcelona, Spain",
        "PackageDetails": "Explore Sagrada Familia, Park Guell, and Gothic Quarter. Relax on beautiful beaches and enjoy authentic Spanish tapas and wine.",
        "rating": 4.7,
        "reviews": 29,
        "image_url": "https://images.unsplash.com/photo-1583427314550-b323d3a05f20?w=400&h=300&fit=crop",
        "hero_image_url": "https://images.unsplash.com/photo-1570077188670-e3a8d69ac4ff?w=800&h=400&fit=crop"
    }
]

# In-memory storage for user sessions, wishlists, and reviews (in production use database)
user_sessions = {}
registered_users = {}  # Store registered users: {email: {password, fullname, mobile}}
wishlists = {}
reviews = {}
user_profiles = {}  # Store user profile information including profile photos
bookings_store = []
pending_bookings = {}  # Store bookings awaiting payment

def get_user_profile_url(name: str, email: str = ""):
    """Generate a profile photo URL for a user based on their name"""
    # Use UI Avatars API to generate avatar from user initials
    initials = "".join([word[0].upper() for word in name.split() if word])[:2]
    return f"https://ui-avatars.com/api/?name={initials}&background=667eea&color=fff&size=200&bold=true"

def get_destination_profile_url(location: str):
    """Generate a destination profile photo URL"""
    # Use Unsplash search to get destination images
    destination_images = {
        "paris": "https://images.unsplash.com/photo-1549144511-f099e773c147?w=150&h=150&fit=crop",
        "tokyo": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=150&h=150&fit=crop",
        "bali": "https://images.unsplash.com/photo-1555400038-63f5ba517a47?w=150&h=150&fit=crop",
        "new york": "https://images.unsplash.com/photo-1508974239320-0a029497e820?w=150&h=150&fit=crop",
        "swiss": "https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?w=150&h=150&fit=crop",
        "dubai": "https://images.unsplash.com/photo-1546412414-e1885259563a?w=150&h=150&fit=crop",
        "kerala": "https://images.unsplash.com/photo-1548013146-72479768bada?w=150&h=150&fit=crop",
        "barcelona": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=150&h=150&fit=crop",
        "london": "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=150&h=150&fit=crop",
        "greece": "https://images.unsplash.com/photo-1504457047772-da678b1c7de8?w=150&h=150&fit=crop",
        "maldives": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=150&h=150&fit=crop",
        "thailand": "https://images.unsplash.com/photo-1519451241324-20b4ea2c4220?w=150&h=150&fit=crop",
    }
    
    location_lower = location.lower()
    for key, url in destination_images.items():
        if key in location_lower:
            return url
    return "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=150&h=150&fit=crop"

def get_package_gallery_images(location: str):
    """Get multiple gallery images for a package location"""
    gallery_images = {
        "paris": [
            "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1499856871951-5a90bb467b70?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1549144511-f099e773c147?w=800&h=600&fit=crop"
        ],
        "tokyo": [
            "https://images.unsplash.com/photo-1540959375944-7049f642e9a4?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=800&h=600&fit=crop"
        ],
        "bali": [
            "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1559628376-f3fe5f782a2e?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1555400038-63f5ba517a47?w=800&h=600&fit=crop"
        ],
        "new york": [
            "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1518391846015-55a9cc003b25?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1485871981521-5b1fd3805eee?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1508974239320-0a029497e820?w=800&h=600&fit=crop"
        ],
        "swiss": [
            "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1527004013197-933c4bb611b3?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?w=800&h=600&fit=crop"
        ],
        "dubai": [
            "https://images.unsplash.com/photo-1512453391351-aca07d146864?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1518684079-3c830dcef090?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1582672060674-bc2bd808a8b5?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1546412414-e1885259563a?w=800&h=600&fit=crop"
        ],
        "kerala": [
            "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1588409002681-b3c6c4e5e6e3?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1548013146-72479768bada?w=800&h=600&fit=crop"
        ],
        "barcelona": [
            "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1523531294919-4bcd7c65e216?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1511527661048-7fe73d85e9a4?w=800&h=600&fit=crop",
            "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=800&h=600&fit=crop"
        ],
    }
    
    location_lower = location.lower()
    for key, images in gallery_images.items():
        if key in location_lower:
            return images
    
    # Default images if location not found
    return [
        "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=800&h=600&fit=crop",
        "https://images.unsplash.com/photo-1501442693257-7275eac17227?w=800&h=600&fit=crop",
        "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=800&h=600&fit=crop"
    ]

def get_packages():
    """Get packages from database or return demo data if empty"""
    try:
        packages = supabase.table("tbltourpackages").select("*").execute()
        if packages.data and len(packages.data) > 0:
            return packages.data
    except:
        pass
    return DEMO_PACKAGES

# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request, sort: str = "featured", min_price: int = 0, max_price: int = 999999, user_email: Optional[str] = Cookie(None)):
    packages = get_packages()
    
    # Add image URLs to each package (use existing or generate from location)
    for package in packages:
        if 'image_url' not in package:
            package['image_url'] = get_image_url(package.get("PackageLocation", ""))
        if 'hero_image_url' not in package:
            package['hero_image_url'] = get_hero_image_url(package.get("PackageLocation", ""))
        if 'profile_photo' not in package:
            package['profile_photo'] = get_destination_profile_url(package.get("PackageLocation", ""))
    
    # Apply price filtering
    filtered = [p for p in packages if min_price <= p.get("PackagePrice", 0) <= max_price]
    
    # Apply sorting
    if sort == "price_low":
        filtered = sorted(filtered, key=lambda x: x.get("PackagePrice", 0))
    elif sort == "price_high":
        filtered = sorted(filtered, key=lambda x: x.get("PackagePrice", 0), reverse=True)
    elif sort == "rating":
        filtered = sorted(filtered, key=lambda x: x.get("rating", 0), reverse=True)
    elif sort == "popular":
        filtered = sorted(filtered, key=lambda x: x.get("reviews", 0), reverse=True)
    
    featured = filtered[:3] if filtered else []
    
    current_user = user_email if user_email and user_email in user_sessions else None
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "packages": filtered,
        "featured": featured,
        "current_user": current_user,
        "sort": sort,
        "min_price": min_price,
        "max_price": max_price
    })

@app.get("/search", response_class=HTMLResponse)
async def search(request: Request, query: str = "", sort: str = "featured", min_price: int = 0, max_price: int = 999999, location: str = ""):
    packages = get_packages()
    
    # Add image URLs to each package (use existing or generate from location)
    for package in packages:
        if 'image_url' not in package:
            package['image_url'] = get_image_url(package.get("PackageLocation", ""))
        if 'hero_image_url' not in package:
            package['hero_image_url'] = get_hero_image_url(package.get("PackageLocation", ""))
        if 'profile_photo' not in package:
            package['profile_photo'] = get_destination_profile_url(package.get("PackageLocation", ""))
    
    # Apply search filter
    if query:
        filtered = [p for p in packages if query.lower() in p.get("PackageName", "").lower() or query.lower() in p.get("PackageDetails", "").lower()]
    else:
        filtered = packages
    
    # Apply location filter
    if location:
        filtered = [p for p in filtered if location.lower() in p.get("PackageLocation", "").lower()]
    
    # Apply price filtering
    filtered = [p for p in filtered if min_price <= p.get("PackagePrice", 0) <= max_price]
    
    # Apply sorting
    if sort == "price_low":
        filtered = sorted(filtered, key=lambda x: x.get("PackagePrice", 0))
    elif sort == "price_high":
        filtered = sorted(filtered, key=lambda x: x.get("PackagePrice", 0), reverse=True)
    elif sort == "rating":
        filtered = sorted(filtered, key=lambda x: x.get("rating", 0), reverse=True)
    elif sort == "popular":
        filtered = sorted(filtered, key=lambda x: x.get("reviews", 0), reverse=True)
    
    # Get unique locations for filter
    all_locations = list(set([p.get("PackageLocation", "").split(",")[0] for p in packages]))
    
    return templates.TemplateResponse("search.html", {
        "request": request,
        "results": filtered,
        "query": query,
        "sort": sort,
        "min_price": min_price,
        "max_price": max_price,
        "location": location,
        "locations": all_locations
    })

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(email: str = Form(...), password: str = Form(...)):
    username = email.strip().lower()
    pwd = password.strip()
    
    # Validate input
    if not username or not pwd:
        return RedirectResponse(url="/login?error=1", status_code=303)
    
    # Check hardcoded admin account
    if username == "prashant" and pwd == "prashant@123":
        display_name = "Prashant"
        profile_photo = get_user_profile_url(display_name, username)
        user_sessions[username] = {
            "email": username,
            "name": display_name,
            "profile_photo": profile_photo,
            "login_time": datetime.now()
        }
        user_profiles[username] = {
            "email": username,
            "name": display_name,
            "profile_photo": profile_photo
        }
        response = RedirectResponse(url="/dashboard", status_code=303)
        response.set_cookie(
            key="user_email",
            value=username,
            max_age=3600*24,
            httponly=True,
            samesite="lax"
        )
        return response
    
    # Check registered users - must match both email and password
    if username in registered_users:
        user_data = registered_users[username]
        # Verify password matches
        if user_data.get("password") == pwd:
            display_name = user_data["fullname"]
            profile_photo = get_user_profile_url(display_name, username)
            
            user_sessions[username] = {
                "email": username,
                "name": display_name,
                "profile_photo": profile_photo,
                "login_time": datetime.now()
            }
            
            user_profiles[username] = {
                "email": username,
                "name": display_name,
                "profile_photo": profile_photo
            }
            
            response = RedirectResponse(url="/dashboard", status_code=303)
            response.set_cookie(
                key="user_email",
                value=username,
                max_age=3600*24,
                httponly=True,
                samesite="lax"
            )
            return response
    
    # Login failed - invalid credentials
    return RedirectResponse(url="/login?error=1", status_code=303)

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
async def register(request: Request, fullname: str = Form(...), email: str = Form(...), mobile: str = Form(...), password: str = Form(...)):
    # Validate email format
    email = email.strip().lower()
    
    # Check if user already exists
    if email in registered_users:
        return RedirectResponse(url="/register?error=exists", status_code=303)
    
    # Store user in memory
    registered_users[email] = {
        "password": password.strip(),
        "fullname": fullname.strip(),
        "mobile": mobile.strip(),
        "registered_date": datetime.now().isoformat()
    }
    
    # Redirect to login with success message
    return RedirectResponse(url="/login?registered=1", status_code=303)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    
    # Try to read from database; fallback to empty if unavailable
    try:
        bookings_response = supabase.table("tblbooking").select("*").eq("UserEmail", user_email).execute()
        bookings = bookings_response.data or []
    except Exception:
        bookings = []
    memory_bookings = [b for b in bookings_store if b.get("UserEmail") == user_email]
    bookings = bookings + memory_bookings
    try:
        user_data_resp = supabase.table("tblusers").select("*").eq("EmailId", user_email).execute()
        user_data = user_data_resp.data or []
    except Exception:
        user_data = []
    
    # Get user info
    user_info = user_data[0] if user_data else {}
    user_name = user_info.get("FullName", "User")
    user_phone = user_info.get("MobileNumber", "")
    
    # Get detailed booking info with package details
    bookings_with_details = []
    if bookings:
        try:
            packages_response = supabase.table("tbltourpackages").select("*").execute()
            packages_map = {p["PackageId"]: p for p in (packages_response.data or [])}
        except Exception:
            packages_map = {}
        
        for booking in bookings:
            package_id = booking.get("PackageId")
            package = packages_map.get(package_id, {})
            bookings_with_details.append({
                **booking,
                "PackageName": package.get("PackageName", "Unknown"),
                "location": package.get("PackageLocation", "Unknown"),
                "price": package.get("PackagePrice", 0),
                "from_date": booking.get("FromDate", ""),
                "to_date": booking.get("ToDate", ""),
                "comment": booking.get("Comment", "")
            })
    
    # Get user reviews
    user_reviews = []
    for key, review_list in reviews.items():
        if key.startswith("package_"):
            for review in review_list:
                if review.get("email") == user_email:
                    package_id = int(key.split("_")[1])
                    user_reviews.append({
                        "package_id": package_id,
                        "rating": review.get("rating", 0),
                        "text": review.get("text", "")
                    })
    
    # Get wishlist count
    wishlist_count = len(wishlists.get(user_email, []))
    
    # Get unique destinations from bookings
    destinations = set()
    for booking in bookings_with_details:
        if booking.get("location"):
            destinations.add(booking.get("location"))
    
    # Get user profile photo
    user_profile_photo = user_sessions.get(user_email, {}).get("profile_photo")
    if not user_profile_photo:
        user_profile_photo = get_user_profile_url(user_name, user_email)
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user_name": user_name,
        "user_email": user_email,
        "user_phone": user_phone,
        "user_profile_photo": user_profile_photo,
        "bookings": bookings_with_details,
        "user_reviews": user_reviews,
        "wishlist_count": wishlist_count,
        "review_count": len(user_reviews),
        "destinations": destinations
    })

@app.get("/package/{id}", response_class=HTMLResponse)
async def package_detail(request: Request, id: int, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    packages = get_packages()
    package = next((p for p in packages if p.get("PackageId") == id or p.get("id") == id), None)
    
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    # Add image URLs to package
    if 'image_url' not in package:
        package['image_url'] = get_image_url(package.get("PackageLocation", ""))
    if 'hero_image_url' not in package:
        package['hero_image_url'] = get_hero_image_url(package.get("PackageLocation", ""))
    if 'profile_photo' not in package:
        package['profile_photo'] = get_destination_profile_url(package.get("PackageLocation", ""))
    
    # Get gallery images for this package
    gallery_images = get_package_gallery_images(package.get("PackageLocation", ""))
    
    package_reviews = reviews.get(f"package_{id}", [])
    avg_rating = sum([r.get("rating", 0) for r in package_reviews]) / len(package_reviews) if package_reviews else package.get("rating", 0)
    
    current_user = user_email if user_email and user_email in user_sessions else None
    
    return templates.TemplateResponse("package.html", {
        "request": request,
        "package": package,
        "gallery_images": gallery_images,
        "reviews": package_reviews,
        "avg_rating": round(avg_rating, 1),
        "current_user": current_user
    })

@app.post("/book")
async def book_package(request: Request, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    # Check if user is logged in
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    
    # Parse form data manually
    form_data = await request.form()
    
    package_id = int(form_data.get("package_id"))
    user_email = form_data.get("user_email")
    from_date = form_data.get("from_date")
    to_date = form_data.get("to_date")
    guests = int(form_data.get("guests", 1))
    comment = form_data.get("comment", "")
    full_name = form_data.get("full_name", "")
    phone_number = form_data.get("phone_number", "")

    # Verify email matches authenticated user
    if cookie_email != user_email:
        return RedirectResponse(url="/login", status_code=303)

    # Get package details for payment
    packages = get_packages()
    package = next((p for p in packages if p.get("PackageId") == package_id), {})

    # Calculate total amount based on guests
    base_price = int(package.get("PackagePrice", 0))
    total_amount = base_price * int(guests)

    # Store booking temporarily for payment processing
    booking_data = {
        "PackageId": int(package_id),
        "UserEmail": user_email,
        "FullName": full_name,
        "PhoneNumber": phone_number,
        "FromDate": from_date,
        "ToDate": to_date,
        "Comment": comment if comment else "",
        "NumberOfGuests": int(guests),
        "BookingDate": datetime.now().isoformat(),
        "PackageName": package.get("PackageName", "Unknown Package"),
        "PackagePrice": base_price,
        "TotalAmount": total_amount
    }

    # Generate unique booking ID
    booking_id = f"BOOK_{int(datetime.now().timestamp())}_{package_id}"
    pending_bookings[booking_id] = booking_data

    # Create response with redirect and maintain cookie
    response = RedirectResponse(url=f"/payment/{booking_id}", status_code=303)
    response.set_cookie(
        key="user_email", 
        value=user_email, 
        httponly=True, 
        max_age=3600*24,
        samesite="lax"
    )
    return response


@app.post("/add-review")
async def add_review(request: Request, user_email: Optional[str] = Cookie(None)):
    try:
        data = await request.json()
        package_id = data.get("package_id")
        rating = data.get("rating")
        text = data.get("text")
        
        if not user_email or user_email not in user_sessions:
            return JSONResponse({"status": "error", "message": "Please login first"}, status_code=401)
        
        key = f"package_{package_id}"
        if key not in reviews:
            reviews[key] = []
        
        reviews[key].append({
            "email": user_email,
            "rating": int(rating),
            "text": text,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        
        return JSONResponse({"status": "success", "message": "Review added successfully"})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=400)

@app.get("/payment/{booking_id}", response_class=HTMLResponse)
async def payment_page(request: Request, booking_id: str, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    # Get booking data first
    booking = pending_bookings.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    # Use booking email as the authenticated user
    user_email = booking.get("UserEmail")
    
    # Ensure user is in session
    if user_email not in user_sessions:
        # Add to session if not present
        user_sessions[user_email] = {
            "email": user_email,
            "name": user_email.split('@')[0].title(),
            "profile_photo": get_user_profile_url(user_email.split('@')[0].title(), user_email),
            "login_time": datetime.now()
        }
    
    total_amount = booking.get("TotalAmount", booking["PackagePrice"] * booking["NumberOfGuests"])
    
    response = templates.TemplateResponse("payment.html", {
        "request": request,
        "booking_id": booking_id,
        "package_id": booking["PackageId"],
        "package_name": booking["PackageName"],
        "user_email": booking["UserEmail"],
        "from_date": booking["FromDate"],
        "to_date": booking["ToDate"],
        "guests": booking["NumberOfGuests"],
        "total_amount": total_amount
    })
    
    # Set cookie to maintain session
    response.set_cookie(
        key="user_email",
        value=user_email,
        httponly=True,
        max_age=3600*24,
        samesite="lax"
    )
    
    return response

@app.post("/process-payment")
async def process_payment(
    booking_id: str = Form(...),
    package_id: int = Form(...),
    user_email: str = Form(...),
    from_date: str = Form(...),
    to_date: str = Form(...),
    guests: int = Form(...),
    total_amount: int = Form(...),
    payment_method: str = Form(...),
    upi_id: str = Form(default=""),
    cookie_email: Optional[str] = Cookie(None, alias="user_email")
):
    # Check if user is logged in
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    
    # Verify email matches authenticated user
    if cookie_email != user_email:
        return RedirectResponse(url="/login", status_code=303)
    
    # Validate UPI payment (only accept payments from the specific UPI ID)
    if payment_method == "upi" and upi_id != "9108627358@naviaxis":
        raise HTTPException(status_code=400, detail="Invalid UPI ID. Please use 9108627358@naviaxis")
    
    # Get booking data
    booking = pending_bookings.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    try:
        # Try to save to database first
        supabase.table("tblbooking").insert({
            "PackageId": package_id,
            "UserEmail": user_email,
            "FromDate": from_date,
            "ToDate": to_date,
            "Comment": booking.get("Comment", ""),
            "NumberOfGuests": guests,
            "BookingDate": datetime.now().isoformat(),
            "PaymentMethod": payment_method,
            "PaymentStatus": "completed",
            "TotalAmount": total_amount
        }).execute()
    except Exception as e:
        # Fallback to in-memory storage if database fails
        bookings_store.append({
            "PackageId": int(package_id),
            "UserEmail": user_email,
            "FromDate": from_date,
            "ToDate": to_date,
            "Comment": booking.get("Comment", ""),
            "NumberOfGuests": int(guests),
            "BookingDate": datetime.now().isoformat(),
            "PaymentMethod": payment_method,
            "PaymentStatus": "completed",
            "TotalAmount": total_amount
        })
    
    # Remove from pending bookings
    if booking_id in pending_bookings:
        del pending_bookings[booking_id]
    
    # Redirect to payment success page
    return RedirectResponse(url=f"/payment-success/{booking_id}/{payment_method}", status_code=303)

@app.get("/payment-success/{booking_id}/{payment_method}", response_class=HTMLResponse)
async def payment_success(request: Request, booking_id: str, payment_method: str, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    # Check if user is logged in
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    
    # Find the booking in either database or in-memory store
    booking = None
    
    # First check in-memory store
    for b in bookings_store:
        if b.get("UserEmail") == cookie_email and b.get("PackageId") is not None:
            booking = b
            break
    
    # If not found in memory, try to get from pending (recently processed)
    if not booking and booking_id in pending_bookings:
        booking = pending_bookings[booking_id]
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    total_amount = booking.get("TotalAmount", booking.get("PackagePrice", 0) * booking.get("NumberOfGuests", 1))
    
    return templates.TemplateResponse("payment_success.html", {
        "request": request,
        "booking_id": booking_id,
        "package_name": booking.get("PackageName", "Unknown Package"),
        "user_email": booking.get("UserEmail", ""),
        "full_name": booking.get("FullName", ""),
        "phone_number": booking.get("PhoneNumber", ""),
        "from_date": booking.get("FromDate", ""),
        "to_date": booking.get("ToDate", ""),
        "guests": booking.get("NumberOfGuests", 1),
        "total_amount": total_amount,
        "payment_method": payment_method
    })

@app.get("/cancel-booking/{booking_id}", response_class=HTMLResponse)
async def cancel_booking(request: Request, booking_id: str, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    """Cancel a booking"""
    # Remove from pending bookings if exists
    if booking_id in pending_bookings:
        del pending_bookings[booking_id]
    
    # Remove from bookings store if user is logged in
    if cookie_email and cookie_email in user_sessions:
        bookings_store[:] = [b for b in bookings_store if b.get("UserEmail") != cookie_email or str(b.get("PackageId")) != booking_id]
    
    # Show cancellation page
    return templates.TemplateResponse("booking_cancelled.html", {
        "request": request,
        "booking_id": booking_id
    })

@app.post("/cancel-booking")
async def cancel_booking_post(request: Request, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    """Cancel a booking via POST request"""
    try:
        form_data = await request.form()
        booking_id = form_data.get("booking_id", "")
        
        # Remove from pending bookings if exists
        if booking_id and booking_id in pending_bookings:
            del pending_bookings[booking_id]
        
        # Remove from bookings store if user is logged in
        if cookie_email and cookie_email in user_sessions:
            bookings_store[:] = [b for b in bookings_store if b.get("UserEmail") != cookie_email]
        
        # Show cancellation page
        return templates.TemplateResponse("booking_cancelled.html", {
            "request": request,
            "booking_id": booking_id
        })
    except Exception as e:
        # Fallback to cancellation page
        return templates.TemplateResponse("booking_cancelled.html", {
            "request": request,
            "booking_id": "unknown"
        })

@app.post("/wishlist/add")
async def add_to_wishlist(request: Request, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return JSONResponse({"status": "error", "message": "Please login first"}, status_code=401)
    
    try:
        data = await request.json()
        package_id = data.get("package_id")
        
        if user_email not in wishlists:
            wishlists[user_email] = []
        
        key = f"package_{package_id}"
        if key not in wishlists[user_email]:
            wishlists[user_email].append(key)
        
        return JSONResponse({"status": "success", "message": "Added to wishlist"})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=400)

@app.post("/wishlist/remove")
async def remove_from_wishlist(request: Request, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return JSONResponse({"status": "error", "message": "Please login first"}, status_code=401)
    
    try:
        data = await request.json()
        package_id = data.get("package_id")
        
        if user_email in wishlists:
            key = f"package_{package_id}"
            if key in wishlists[user_email]:
                wishlists[user_email].remove(key)
        
        return JSONResponse({"status": "success", "message": "Removed from wishlist"})
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=400)

@app.get("/wishlist", response_class=HTMLResponse)
async def view_wishlist(request: Request, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    
    wishlist_keys = wishlists.get(user_email, [])
    package_ids = [int(k.split("_")[1]) for k in wishlist_keys if k.startswith("package_")]
    
    packages = get_packages()
    
    # Add image URLs to each package (use existing or generate from location)
    for package in packages:
        if 'image_url' not in package:
            package['image_url'] = get_image_url(package.get("PackageLocation", ""))
        if 'hero_image_url' not in package:
            package['hero_image_url'] = get_hero_image_url(package.get("PackageLocation", ""))
        if 'profile_photo' not in package:
            package['profile_photo'] = get_destination_profile_url(package.get("PackageLocation", ""))
    
    wishlist_packages = [p for p in packages if p.get("PackageId") in package_ids or p.get("id") in package_ids]
    
    return templates.TemplateResponse("wishlist.html", {
        "request": request,
        "wishlist": wishlist_packages,
        "user": user_sessions.get(user_email)
    })

@app.get("/logout")
async def logout(user_email: Optional[str] = Cookie(None)):
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_email")
    if user_email and user_email in user_sessions:
        user_sessions.pop(user_email, None)
    return response
