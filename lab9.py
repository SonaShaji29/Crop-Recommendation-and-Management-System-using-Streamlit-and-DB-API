
import sqlite3

# 1. DATABASE CONNECTIVITY

conn = sqlite3.connect("crop_database.db")
cursor = conn.cursor()

print("SQLite Database Connected Successfully!")


# 2. CREATE TABLE

cursor.execute("""
CREATE TABLE IF NOT EXISTS crops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    crop_name TEXT NOT NULL,
    season TEXT,
    nitrogen REAL,
    phosphorus REAL,
    potassium REAL,
    temperature REAL,
    humidity REAL,
    ph REAL,
    rainfall REAL
)
""")

conn.commit()

print("Crop Table Created Successfully!")


# 3. CREATE - INSERT CROP

def insert_crop():

    name = input("Enter Crop Name: ")
    season = input("Enter Season: ")

    N = float(input("Enter Nitrogen: "))
    P = float(input("Enter Phosphorus: "))
    K = float(input("Enter Potassium: "))
    temperature = float(input("Enter Temperature: "))
    humidity = float(input("Enter Humidity: "))
    ph = float(input("Enter pH: "))
    rainfall = float(input("Enter Rainfall: "))

    try:
        cursor.execute("""
        INSERT INTO crops
        (crop_name, season, nitrogen, phosphorus, potassium,
         temperature, humidity, ph, rainfall)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, season, N, P, K,
              temperature, humidity, ph, rainfall))

        conn.commit()

        print("Crop Inserted Successfully!")

    except sqlite3.Error as e:
        conn.rollback()
        print("Error:", e)


# 4. READ - DISPLAY ALL CROPS

def display_crops():

    cursor.execute("SELECT * FROM crops")

    records = cursor.fetchall()

    print("\n----- ALL CROP RECORDS -----")

    if not records:
        print("No crop records found.")

    for row in records:
        print(row)


# 5. CONDITIONAL READ - SEARCH CROP

def search_crop():

    name = input("Enter Crop Name to Search: ")

    cursor.execute(
        "SELECT * FROM crops WHERE crop_name = ?",
        (name,)
    )

    record = cursor.fetchall()

    if record:
        print("\nCrop Found:")
        for row in record:
            print(row)
    else:
        print("Crop Not Found!")


# 6. UPDATE - MODIFY CROP

def update_crop():

    crop_id = int(input("Enter Crop ID to Update: "))

    temperature = float(input("Enter New Temperature: "))
    rainfall = float(input("Enter New Rainfall: "))

    try:
        cursor.execute("""
        UPDATE crops
        SET temperature = ?, rainfall = ?
        WHERE id = ?
        """, (temperature, rainfall, crop_id))

        conn.commit()

        if cursor.rowcount > 0:
            print("Crop Updated Successfully!")
        else:
            print("Crop ID Not Found!")

    except sqlite3.Error as e:
        conn.rollback()
        print("Error:", e)


# 7. DELETE - REMOVE CROP

def delete_crop():

    crop_id = int(input("Enter Crop ID to Delete: "))

    try:
        cursor.execute(
            "DELETE FROM crops WHERE id = ?",
            (crop_id,)
        )

        conn.commit()

        if cursor.rowcount > 0:
            print("Crop Deleted Successfully!")
        else:
            print("Crop ID Not Found!")

    except sqlite3.Error as e:
        conn.rollback()
        print("Error:", e)


# 8. MAIN MENU

try:

    while True:

        print("\n===== CROP DATABASE SYSTEM =====")
        print("1. Insert Crop")
        print("2. Display All Crops")
        print("3. Search Crop")
        print("4. Update Crop")
        print("5. Delete Crop")
        print("6. Exit")

        choice = input("Enter Your Choice: ")

        try:

            if choice == "1":
                insert_crop()

            elif choice == "2":
                display_crops()

            elif choice == "3":
                search_crop()

            elif choice == "4":
                update_crop()

            elif choice == "5":
                delete_crop()

            elif choice == "6":
                print("Thank You!")
                break

            else:
                print("Invalid Choice!")

        except ValueError:
            print("Please enter valid input!")

finally:

    cursor.close()
    conn.close()

    print("SQLite Database Connection Closed!")
