from fastapi import FastAPI, Request, Form, HTTPException, Depends, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from supabase import create_client, Client
import os
from datetime import datetime, timedelta
from typing import Optional
import json

app = FastAPI()

# Supabase setup
SUPABASE_URL = "https://rrnwzehjjcmiolbtjjid.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJybnd6ZWhqamNtaW9sYnRqamlkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzE1NTk1NDIsImV4cCI6MjA4NzEzNTU0Mn0.IzTTZh7HM6S4seiUR8THpsRibpwWEnzvcZnFGfHq6is"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Templates
templates = Jinja2Templates(directory="templates")

# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Demo packages data (for testing when database is empty)
DEMO_PACKAGES = [
    {
        "id": 1,
        "PackageId": 1,
        "PackageName": "Paris Romance Tour",
        "PackagePrice": 85000,
        "PackageLocation": "Paris, France",
        "PackageDetails": "Experience the magic of Paris with guided tours of the Eiffel Tower, Louvre Museum, and romantic Seine River cruises. Enjoy French cuisine and wine tasting.",
        "rating": 4.8,
        "reviews": 34
    },
    {
        "id": 2,
        "PackageId": 2,
        "PackageName": "Tokyo Adventure",
        "PackagePrice": 95000,
        "PackageLocation": "Tokyo, Japan",
        "PackageDetails": "Discover the vibrant culture of Tokyo with visits to ancient temples, modern technology centers, and bustling street markets. Experience traditional Japanese hospitality.",
        "rating": 4.7,
        "reviews": 28
    },
    {
        "id": 3,
        "PackageId": 3,
        "PackageName": "Bali Escape",
        "PackagePrice": 55000,
        "PackageLocation": "Bali, Indonesia",
        "PackageDetails": "Relax in tropical paradise with beach resorts, temple visits, and spa treatments. Explore rice terraces and enjoy water sports activities.",
        "rating": 4.9,
        "reviews": 42
    },
    {
        "id": 4,
        "PackageId": 4,
        "PackageName": "New York Metropolitan",
        "PackagePrice": 75000,
        "PackageLocation": "New York, USA",
        "PackageDetails": "Experience the energy of NYC with Broadway shows, museum visits, and iconic landmarks. Don't miss the Empire State Building and Central Park.",
        "rating": 4.6,
        "reviews": 31
    },
    {
        "id": 5,
        "PackageId": 5,
        "PackageName": "Swiss Alpine Trek",
        "PackagePrice": 125000,
        "PackageLocation": "Swiss Alps, Switzerland",
        "PackageDetails": "Adventure through stunning mountain scenery with hiking, cable car rides, and luxury resort stays. Visit charming villages and pristine lakes.",
        "rating": 4.9,
        "reviews": 25
    },
    {
        "id": 6,
        "PackageId": 6,
        "PackageName": "Dubai Luxury Experience",
        "PackagePrice": 110000,
        "PackageLocation": "Dubai, UAE",
        "PackageDetails": "Indulge in luxury with desert safaris, shopping in world-class malls, beach clubs, and iconic skyscraper visits. Experience Arabian hospitality.",
        "rating": 4.7,
        "reviews": 38
    },
    {
        "id": 7,
        "PackageId": 7,
        "PackageName": "Kerala Backwater Cruise",
        "PackagePrice": 35000,
        "PackageLocation": "Kerala, India",
        "PackageDetails": "Cruise through serene backwaters on traditional houseboats. Enjoy ayurveda treatments, coconut plantations, and fresh seafood.",
        "rating": 4.8,
        "reviews": 45
    },
    {
        "id": 8,
        "PackageId": 8,
        "PackageName": "Barcelona Beach & Culture",
        "PackagePrice": 68000,
        "PackageLocation": "Barcelona, Spain",
        "PackageDetails": "Explore Sagrada Familia, Park Guell, and Gothic Quarter. Relax on beautiful beaches and enjoy authentic Spanish tapas and wine.",
        "rating": 4.7,
        "reviews": 29
    }
]

# In-memory storage for user sessions, wishlists, and reviews (in production use database)
user_sessions = {}
wishlists = {}
reviews = {}
bookings_store = []
pending_bookings = {}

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
async def home(request: Request, sort: str = "featured", min_price: int = 0, max_price: int = 999999):
    packages = get_packages()
    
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
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "packages": filtered,
        "featured": featured,
        "sort": sort,
        "min_price": min_price,
        "max_price": max_price
    })

@app.get("/search", response_class=HTMLResponse)
async def search(request: Request, query: str = "", sort: str = "featured", min_price: int = 0, max_price: int = 999999, location: str = ""):
    packages = get_packages()
    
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
    if username == "prashant" and pwd == "prashant@123":
        user_sessions[username] = {
            "email": username,
            "name": "Prashant",
            "login_time": datetime.now()
        }
        response = RedirectResponse(url="/dashboard", status_code=303)
        response.set_cookie(key="user_email", value=username, max_age=3600*24)
        return response
    return RedirectResponse(url="/login?error=1", status_code=303)

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
async def register(request: Request, fullname: str = Form(...), email: str = Form(...), mobile: str = Form(...), password: str = Form(...)):
    return RedirectResponse(url="/login?useStatic=1", status_code=303)

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    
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
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user_name": user_name,
        "user_email": user_email,
        "user_phone": user_phone,
        "bookings": bookings_with_details,
        "user_reviews": user_reviews,
        "wishlist_count": wishlist_count,
        "review_count": len(user_reviews),
        "destinations": destinations
    })

@app.get("/logout")
async def logout(user_email: Optional[str] = Cookie(None)):
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_email")
    if user_email and user_email in user_sessions:
        user_sessions.pop(user_email, None)
    return response

@app.get("/package/{id}", response_class=HTMLResponse)
async def package_detail(request: Request, id: int, user_email: Optional[str] = Cookie(None)):
    if not user_email or user_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    packages = get_packages()
    package = next((p for p in packages if p.get("PackageId") == id or p.get("id") == id), None)
    
    if not package:
        raise HTTPException(status_code=404, detail="Package not found")
    
    package_reviews = reviews.get(f"package_{id}", [])
    avg_rating = sum([r.get("rating", 0) for r in package_reviews]) / len(package_reviews) if package_reviews else package.get("rating", 0)
    
    current_user = user_email if user_email and user_email in user_sessions else None
    
    return templates.TemplateResponse("package.html", {
        "request": request,
        "package": package,
        "reviews": package_reviews,
        "avg_rating": round(avg_rating, 1),
        "current_user": current_user
    })

@app.post("/book")
async def book_package(
    package_id: int = Form(...),
    user_email: str = Form(...),
    from_date: str = Form(...),
    to_date: str = Form(...),
    comment: str = Form(default=""),
    guests: int = Form(default=1),
    cookie_email: Optional[str] = Cookie(None, alias="user_email")
):
    if not cookie_email or cookie_email not in user_sessions or cookie_email != user_email:
        return RedirectResponse(url="/login", status_code=303)
    packages = get_packages()
    package = next((p for p in packages if p.get("PackageId") == package_id), {})
    booking_data = {
        "PackageId": int(package_id),
        "UserEmail": user_email,
        "FromDate": from_date,
        "ToDate": to_date,
        "Comment": comment,
        "NumberOfGuests": int(guests),
        "BookingDate": datetime.now().isoformat(),
        "PackageName": package.get("PackageName", "Unknown Package"),
        "PackagePrice": package.get("PackagePrice", 0)
    }
    booking_id = f"BOOK_{int(datetime.now().timestamp())}_{package_id}"
    pending_bookings[booking_id] = booking_data
    return RedirectResponse(url=f"/payment/{booking_id}", status_code=303)

@app.get("/payment/{booking_id}", response_class=HTMLResponse)
async def payment_page(request: Request, booking_id: str, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    booking = pending_bookings.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking["UserEmail"] != cookie_email:
        raise HTTPException(status_code=403, detail="Access denied")
    total_amount = booking["PackagePrice"] * booking["NumberOfGuests"]
    return templates.TemplateResponse("payment.html", {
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
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    if cookie_email != user_email:
        return RedirectResponse(url="/login", status_code=303)
    if payment_method == "upi" and upi_id != "9108627358@naviaxis":
        raise HTTPException(status_code=400, detail="Invalid UPI ID. Please use 9108627358@naviaxis")
    booking = pending_bookings.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    try:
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
    except Exception:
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
    if booking_id in pending_bookings:
        del pending_bookings[booking_id]
    return RedirectResponse(url=f"/payment-success/{booking_id}/{payment_method}", status_code=303)

@app.get("/payment-success/{booking_id}/{payment_method}", response_class=HTMLResponse)
async def payment_success(request: Request, booking_id: str, payment_method: str, cookie_email: Optional[str] = Cookie(None, alias="user_email")):
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    booking = None
    for b in bookings_store:
        if b.get("UserEmail") == cookie_email and b.get("PackageId") is not None:
            booking = b
            break
    if not booking and booking_id in pending_bookings:
        booking = pending_bookings[booking_id]
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    total_amount = booking.get("PackagePrice", 0) * booking.get("NumberOfGuests", 1)
    return templates.TemplateResponse("payment_success.html", {
        "request": request,
        "booking_id": booking_id,
        "package_name": booking.get("PackageName", "Unknown Package"),
        "user_email": booking.get("UserEmail", ""),
        "from_date": booking.get("FromDate", ""),
        "to_date": booking.get("ToDate", ""),
        "guests": booking.get("NumberOfGuests", 1),
        "total_amount": total_amount,
        "payment_method": payment_method
    })

@app.post("/cancel-booking")
async def cancel_booking(
    package_id: int = Form(...),
    from_date: str = Form(...),
    to_date: str = Form(...),
    cookie_email: Optional[str] = Cookie(None, alias="user_email")
):
    if not cookie_email or cookie_email not in user_sessions:
        return RedirectResponse(url="/login", status_code=303)
    try:
        supabase.table("tblbooking").delete().eq("PackageId", package_id).eq("UserEmail", cookie_email).eq("FromDate", from_date).eq("ToDate", to_date).execute()
    except Exception:
        pass
    global bookings_store
    bookings_store = [b for b in bookings_store if not (b.get("PackageId") == int(package_id) and b.get("UserEmail") == cookie_email and b.get("FromDate") == from_date and b.get("ToDate") == to_date)]
    return RedirectResponse(url="/dashboard", status_code=303)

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
    wishlist_packages = [p for p in packages if p.get("PackageId") in package_ids or p.get("id") in package_ids]
    
    return templates.TemplateResponse("wishlist.html", {
        "request": request,
        "wishlist": wishlist_packages,
        "user": user_sessions.get(user_email)
    })

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("user_email")
    user_sessions.clear()
    return response
