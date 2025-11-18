CREATE DATABASE Pharmacy;
USE Pharmacy;

-- Drop tables if already exist (to avoid errors while re-running)
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS Books;
DROP TABLE IF EXISTS Supplied_by;
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Booking;
DROP TABLE IF EXISTS Review;
DROP TABLE IF EXISTS Customer_phone;
DROP TABLE IF EXISTS Customer;
DROP TABLE IF EXISTS Company;
DROP TABLE IF EXISTS Medicine;

-- -------------------------
-- Medicine Table
-- -------------------------
CREATE TABLE Medicine (
    Medicine_id INT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Brand VARCHAR(50),
    Category VARCHAR(30) NOT NULL,
    Unit_price DECIMAL(10,2) CHECK (Unit_price > 0),
    Expiry_date DATE NOT NULL,
    Batch_NO VARCHAR(20) UNIQUE
);

INSERT INTO Medicine VALUES
(1, 'Paracetamol', 'Cipla', 'Tablet', 25.50, '2026-05-15', 'B101'),
(2, 'Amoxicillin', 'SunPharma', 'Capsule', 60.00, '2027-03-01', 'B102'),
(3, 'Cetirizine', 'DrReddy', 'Tablet', 15.00, '2026-11-20', 'B103'),
(4, 'Insulin', 'Biocon', 'Injection', 350.00, '2026-08-30', 'B104'),
(5, 'Vitamin C', 'Himalaya', 'Syrup', 120.00, '2027-01-10', 'B105');


-- -------------------------
-- Company Table
-- -------------------------
CREATE TABLE Company (
    Supplier_id INT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Medicine_id INT,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Company VALUES
(1, 'Cipla Ltd', 1),
(2, 'Sun Pharma', 2),
(3, 'Dr. Reddy Labs', 3),
(4, 'Biocon Ltd', 4),
(5, 'Himalaya Wellness', 5);


-- -------------------------
-- Customer Table
-- -------------------------
CREATE TABLE Customer (
    Customer_id INT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Email VARCHAR(50) UNIQUE,
    Medicine_id INT,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

INSERT INTO Customer VALUES
(1, 'Arjun Kumar', 'arjun@example.com', 1),
(2, 'Priya Nair', 'priya@example.com', 2),
(3, 'Rahul Mehta', 'rahul@example.com', 3),
(4, 'Sneha Rao', 'sneha@example.com', 4),
(5, 'Vikram Singh', 'vikram@example.com', 5);


-- -------------------------
-- Customer Phone Table
-- -------------------------
CREATE TABLE Customer_phone (
    Customer_id INT,
    Phone_no VARCHAR(15) UNIQUE,
    PRIMARY KEY (Customer_id, Phone_no),
    FOREIGN KEY (Customer_id) REFERENCES Customer(Customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Customer_phone VALUES
(1, '9876543210'),
(1, '9123456780'),
(2, '9988776655'),
(3, '9090909090'),
(4, '7000123456');


-- -------------------------
-- Review Table
-- -------------------------
CREATE TABLE Review (
    Review_id INT PRIMARY KEY,
    Rating INT CHECK (Rating BETWEEN 1 AND 5),
    Comment VARCHAR(200),
    Customer_id INT,
    Medicine_id INT,
    FOREIGN KEY (Customer_id) REFERENCES Customer(Customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Review VALUES
(1, 5, 'Very effective for fever', 1, 1),
(2, 4, 'Worked well for infection', 2, 2),
(3, 3, 'Mild effect, okay for allergies', 3, 3),
(4, 5, 'Life saver for diabetes', 4, 4),
(5, 4, 'Boosts immunity', 5, 5);


-- -------------------------
-- Booking Table
-- -------------------------
CREATE TABLE Booking (
    Booking_id INT PRIMARY KEY,
    Price DECIMAL(10,2) CHECK (Price > 0),
    Booking_date DATE DEFAULT (CURRENT_DATE),
    Customer_id INT,
    Medicine_id INT,
    FOREIGN KEY (Customer_id) REFERENCES Customer(Customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Booking VALUES
(101, 50.00, '2025-09-01', 1, 1),
(102, 120.00, '2025-09-02', 2, 2),
(103, 20.00, '2025-09-03', 3, 3),
(104, 400.00, '2025-09-04', 4, 4),
(105, 130.00, '2025-09-05', 5, 5);


-- -------------------------
-- Payment Table
-- -------------------------
CREATE TABLE Payment (
    Payment_id INT PRIMARY KEY,
    Mode VARCHAR(20) NOT NULL CHECK (Mode IN ('Cash', 'Card', 'UPI')),
    Status VARCHAR(20) DEFAULT 'Pending',
    Booking_id INT,
    FOREIGN KEY (Booking_id) REFERENCES Booking(Booking_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Payment VALUES
(201, 'Cash', 'Completed', 101),
(202, 'Card', 'Completed', 102),
(203, 'UPI', 'Pending', 103),
(204, 'Cash', 'Completed', 104),
(205, 'Card', 'Completed', 105);


-- -------------------------
-- Supplied_by Table
-- -------------------------
CREATE TABLE Supplied_by (
    Supplier_id INT,
    Medicine_id INT,
    Company_name VARCHAR(50),
    PRIMARY KEY (Supplier_id, Medicine_id),
    FOREIGN KEY (Supplier_id) REFERENCES Company(Supplier_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Supplied_by VALUES
(1, 1, 'Cipla Ltd'),
(2, 2, 'Sun Pharma'),
(3, 3, 'Dr. Reddy Labs'),
(4, 4, 'Biocon Ltd'),
(5, 5, 'Himalaya Wellness');


-- -------------------------
-- Books Table
-- -------------------------
CREATE TABLE Books (
    Booking_id INT,
    Customer_id INT,
    Medicine_id INT,
    PRIMARY KEY (Booking_id, Customer_id, Medicine_id),
    FOREIGN KEY (Booking_id) REFERENCES Booking(Booking_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (Customer_id) REFERENCES Customer(Customer_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    FOREIGN KEY (Medicine_id) REFERENCES Medicine(Medicine_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

INSERT INTO Books VALUES
(101, 1, 1),
(102, 2, 2),
(103, 3, 3),
(104, 4, 4),
(105, 5, 5);


-- -------------------------
-- Users Table (NEW for Login System)
-- -------------------------
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(50) NOT NULL
);

-- Insert sample users
INSERT INTO users (username, password) VALUES
('user1', 'user123'),
('user2', 'pass456');
