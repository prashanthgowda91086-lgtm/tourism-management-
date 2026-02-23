-- Tourism Management System Database Schema
-- MySQL/MariaDB Version

-- Create Database
CREATE DATABASE IF NOT EXISTS tourism_management;
USE tourism_management;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    mobile VARCHAR(20),
    profile_photo VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_email (email)
);

-- Tour Packages Table
CREATE TABLE IF NOT EXISTS tbltourpackages (
    PackageId INT AUTO_INCREMENT PRIMARY KEY,
    PackageName VARCHAR(255) NOT NULL,
    PackageType VARCHAR(100),
    PackageLocation VARCHAR(255) NOT NULL,
    PackagePrice DECIMAL(10, 2) NOT NULL,
    PackageFeatures TEXT,
    PackageDetails TEXT,
    PackageImage VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_location (PackageLocation),
    INDEX idx_price (PackagePrice)
);

-- Bookings Table
CREATE TABLE IF NOT EXISTS tblbooking (
    BookingId INT AUTO_INCREMENT PRIMARY KEY,
    PackageId INT NOT NULL,
    UserEmail VARCHAR(255) NOT NULL,
    FullName VARCHAR(255),
    PhoneNumber VARCHAR(20),
    FromDate DATE NOT NULL,
    ToDate DATE NOT NULL,
    Comment TEXT,
    NumberOfGuests INT DEFAULT 1,
    TotalAmount DECIMAL(10, 2) NOT NULL,
    BookingDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Status VARCHAR(50) DEFAULT 'pending',
    PaymentMethod VARCHAR(50),
    PaymentStatus VARCHAR(50) DEFAULT 'pending',
    CancellationDate TIMESTAMP NULL,
    FOREIGN KEY (PackageId) REFERENCES tbltourpackages(PackageId) ON DELETE CASCADE,
    INDEX idx_user_email (UserEmail),
    INDEX idx_package (PackageId),
    INDEX idx_booking_date (BookingDate),
    INDEX idx_status (Status)
);

-- Reviews Table
CREATE TABLE IF NOT EXISTS reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    package_id INT NOT NULL,
    user_email VARCHAR(255) NOT NULL,
    rating INT CHECK (rating >= 1 AND rating <= 5),
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (package_id) REFERENCES tbltourpackages(PackageId) ON DELETE CASCADE,
    INDEX idx_package_reviews (package_id),
    INDEX idx_user_reviews (user_email)
);

-- Wishlist Table
CREATE TABLE IF NOT EXISTS wishlist (
    wishlist_id INT AUTO_INCREMENT PRIMARY KEY,
    user_email VARCHAR(255) NOT NULL,
    package_id INT NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (package_id) REFERENCES tbltourpackages(PackageId) ON DELETE CASCADE,
    UNIQUE KEY unique_wishlist (user_email, package_id),
    INDEX idx_user_wishlist (user_email)
);

-- Package Gallery Images Table
CREATE TABLE IF NOT EXISTS package_gallery (
    gallery_id INT AUTO_INCREMENT PRIMARY KEY,
    package_id INT NOT NULL,
    image_url VARCHAR(500) NOT NULL,
    image_caption VARCHAR(255),
    display_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (package_id) REFERENCES tbltourpackages(PackageId) ON DELETE CASCADE,
    INDEX idx_package_gallery (package_id)
);

-- Admin Users Table
CREATE TABLE IF NOT EXISTS admin_users (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(50) DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE
);

-- Insert Sample Data

-- Insert Admin User (password: prashant@123 - should be hashed in production)
INSERT INTO admin_users (username, password, full_name, email, role) VALUES
('prashant', 'prashant@123', 'Prashant Admin', 'prashant@wanderlust.com', 'super_admin');

-- Insert Sample Tour Packages
INSERT INTO tbltourpackages (PackageName, PackageType, PackageLocation, PackagePrice, PackageDetails, PackageImage) VALUES
('Paris Tour', 'International', 'Paris, France', 85000.00, 'Experience the magic of Paris with guided tours of the Eiffel Tower, Louvre Museum, and romantic Seine River cruises. Enjoy French cuisine and wine tasting.', 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=400&h=300&fit=crop'),
('Tokyo Adventure', 'International', 'Tokyo, Japan', 95000.00, 'Discover the vibrant culture of Tokyo with visits to ancient temples, modern technology centers, and bustling street markets. Experience traditional Japanese hospitality.', 'https://images.unsplash.com/photo-1540959375944-7049f642e9a4?w=400&h=300&fit=crop'),
('Bali Escape', 'International', 'Bali, Indonesia', 55000.00, 'Relax in tropical paradise with beach resorts, temple visits, and spa treatments. Explore rice terraces and enjoy water sports activities.', 'https://images.unsplash.com/photo-1501156377163-f3340107be00?w=400&h=300&fit=crop'),
('New York Metropolitan', 'International', 'New York, USA', 75000.00, 'Experience the energy of NYC with Broadway shows, museum visits, and iconic landmarks. Don''t miss the Empire State Building and Central Park.', 'https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=400&h=300&fit=crop'),
('Swiss Alpine Trek', 'International', 'Swiss Alps, Switzerland', 125000.00, 'Adventure through stunning mountain scenery with hiking, cable car rides, and luxury resort stays. Visit charming villages and pristine lakes.', 'https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=400&h=300&fit=crop'),
('Dubai Luxury Experience', 'International', 'Dubai, UAE', 110000.00, 'Indulge in luxury with desert safaris, shopping in world-class malls, beach clubs, and iconic skyscraper visits. Experience Arabian hospitality.', 'https://images.unsplash.com/photo-1512453391351-aca07d146864?w=400&h=300&fit=crop'),
('Kerala Backwater Cruise', 'Domestic', 'Kerala, India', 35000.00, 'Sail through serene backwaters in traditional houseboats. Experience Ayurvedic treatments, local cuisine, and lush green landscapes.', 'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=400&h=300&fit=crop'),
('Barcelona Cultural Tour', 'International', 'Barcelona, Spain', 90000.00, 'Explore Gaudi''s masterpieces, enjoy tapas and sangria, relax on Mediterranean beaches, and experience vibrant nightlife.', 'https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=400&h=300&fit=crop');

-- Insert Sample Gallery Images
INSERT INTO package_gallery (package_id, image_url, image_caption, display_order) VALUES
(1, 'https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&h=600&fit=crop', 'Eiffel Tower', 1),
(1, 'https://images.unsplash.com/photo-1499856871951-5a90bb467b70?w=800&h=600&fit=crop', 'Louvre Museum', 2),
(1, 'https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=800&h=600&fit=crop', 'Arc de Triomphe', 3),
(1, 'https://images.unsplash.com/photo-1549144511-f099e773c147?w=800&h=600&fit=crop', 'Seine River', 4),
(2, 'https://images.unsplash.com/photo-1540959375944-7049f642e9a4?w=800&h=600&fit=crop', 'Tokyo Tower', 1),
(2, 'https://images.unsplash.com/photo-1535632066927-ab7c9ab60908?w=800&h=600&fit=crop', 'Shibuya Crossing', 2),
(2, 'https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=800&h=600&fit=crop', 'Mount Fuji', 3),
(2, 'https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=800&h=600&fit=crop', 'Tokyo Street', 4);

-- Create Views for Analytics

-- View: Popular Packages
CREATE OR REPLACE VIEW popular_packages AS
SELECT 
    p.PackageId,
    p.PackageName,
    p.PackageLocation,
    p.PackagePrice,
    COUNT(DISTINCT b.BookingId) as total_bookings,
    AVG(r.rating) as avg_rating,
    COUNT(DISTINCT r.review_id) as total_reviews
FROM tbltourpackages p
LEFT JOIN tblbooking b ON p.PackageId = b.PackageId
LEFT JOIN reviews r ON p.PackageId = r.package_id
GROUP BY p.PackageId, p.PackageName, p.PackageLocation, p.PackagePrice
ORDER BY total_bookings DESC;

-- View: User Booking History
CREATE OR REPLACE VIEW user_booking_history AS
SELECT 
    b.BookingId,
    b.UserEmail,
    b.FullName,
    b.PhoneNumber,
    p.PackageName,
    p.PackageLocation,
    b.FromDate,
    b.ToDate,
    b.NumberOfGuests,
    b.TotalAmount,
    b.BookingDate,
    b.Status,
    b.PaymentStatus
FROM tblbooking b
JOIN tbltourpackages p ON b.PackageId = p.PackageId
ORDER BY b.BookingDate DESC;

-- View: Revenue Summary
CREATE OR REPLACE VIEW revenue_summary AS
SELECT 
    DATE_FORMAT(BookingDate, '%Y-%m') as month,
    COUNT(*) as total_bookings,
    SUM(TotalAmount) as total_revenue,
    AVG(TotalAmount) as avg_booking_value,
    SUM(CASE WHEN PaymentStatus = 'completed' THEN TotalAmount ELSE 0 END) as confirmed_revenue
FROM tblbooking
GROUP BY DATE_FORMAT(BookingDate, '%Y-%m')
ORDER BY month DESC;

-- Stored Procedures

DELIMITER //

-- Procedure: Cancel Booking
CREATE PROCEDURE cancel_booking(IN booking_id INT)
BEGIN
    UPDATE tblbooking 
    SET Status = 'cancelled', 
        CancellationDate = CURRENT_TIMESTAMP 
    WHERE BookingId = booking_id;
END //

-- Procedure: Get Package Details with Reviews
CREATE PROCEDURE get_package_details(IN pkg_id INT)
BEGIN
    SELECT 
        p.*,
        AVG(r.rating) as avg_rating,
        COUNT(r.review_id) as review_count
    FROM tbltourpackages p
    LEFT JOIN reviews r ON p.PackageId = r.package_id
    WHERE p.PackageId = pkg_id
    GROUP BY p.PackageId;
END //

-- Procedure: Search Packages
CREATE PROCEDURE search_packages(
    IN search_query VARCHAR(255),
    IN min_price DECIMAL(10,2),
    IN max_price DECIMAL(10,2),
    IN location_filter VARCHAR(255)
)
BEGIN
    SELECT * FROM tbltourpackages
    WHERE (search_query IS NULL OR 
           PackageName LIKE CONCAT('%', search_query, '%') OR 
           PackageDetails LIKE CONCAT('%', search_query, '%'))
    AND PackagePrice BETWEEN min_price AND max_price
    AND (location_filter IS NULL OR PackageLocation LIKE CONCAT('%', location_filter, '%'))
    ORDER BY PackagePrice;
END //

DELIMITER ;

-- Create Indexes for Performance
CREATE INDEX idx_booking_status ON tblbooking(Status, PaymentStatus);
CREATE INDEX idx_package_price_location ON tbltourpackages(PackagePrice, PackageLocation);
CREATE INDEX idx_review_rating ON reviews(package_id, rating);

-- Grant Permissions (adjust as needed)
-- GRANT ALL PRIVILEGES ON tourism_management.* TO 'tourism_user'@'localhost' IDENTIFIED BY 'your_password';
-- FLUSH PRIVILEGES;
