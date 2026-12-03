-- MySQL schema for Q9: Crop Recommendation and Management System
-- Run this script in MySQL Workbench or a MySQL client.

CREATE DATABASE IF NOT EXISTS crop_database;
USE crop_database;

CREATE TABLE IF NOT EXISTS crops (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    season VARCHAR(30) NOT NULL,
    nitrogen FLOAT NOT NULL,
    phosphorus FLOAT NOT NULL,
    potassium FLOAT NOT NULL,
    temperature FLOAT NOT NULL,
    humidity FLOAT NOT NULL,
    ph FLOAT NOT NULL,
    rainfall FLOAT NOT NULL
);

-- Optional sample records for testing:
INSERT INTO crops
(crop_name, season, nitrogen, phosphorus, potassium,
 temperature, humidity, ph, rainfall)
VALUES
('Rice', 'Kharif', 14.02, 27.00, 13.00, 25.60, 15.00, 6.50, 140.00),
('Wheat', 'Rabi', 60.00, 35.00, 40.00, 18.00, 65.00, 6.80, 75.00);
