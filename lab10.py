
import streamlit as st
import sqlite3
import mysql.connector
import pandas as pd

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Crop Recommendation and Management System",
    page_icon="🌾",
    layout="wide"
)

st.title("🌾 Crop Recommendation and Management System")
st.write("Manage crop records using SQLite and MySQL databases.")

# ==========================================
# 2. DATABASE SELECTION
# ==========================================

st.sidebar.title("Database Settings")

database = st.sidebar.selectbox(
    "Select Database",
    ["SQLite", "MySQL"]
)

# MySQL connection details

mysql_host = "localhost"
mysql_user = "root"
mysql_password = ""

if database == "MySQL":

    mysql_host = st.sidebar.text_input(
        "Host", "localhost"
    )

    mysql_user = st.sidebar.text_input(
        "Username", "root"
    )

    mysql_password = st.sidebar.text_input(
        "Password", type="password"
    )

# ==========================================
# 3. DATABASE CONNECTION
# ==========================================

def get_connection():

    if database == "SQLite":

        conn = sqlite3.connect("crop_database.db")
        conn.row_factory = sqlite3.Row

        return conn

    else:

        conn = mysql.connector.connect(
            host=mysql_host,
            user=mysql_user,
            password=mysql_password,
            database="crop_database"
        )

        return conn


# ==========================================
# 4. COMMON DATABASE EXECUTION FUNCTION
# ==========================================

def execute_query(query, values=(), fetch=False):

    conn = None
    cursor = None

    try:

        conn = get_connection()

        if database == "SQLite":

            cursor = conn.cursor()
            sql = query

        else:

            cursor = conn.cursor(dictionary=True)

            # Convert SQLite placeholders to MySQL placeholders
            sql = query.replace("?", "%s")

        cursor.execute(sql, values)

        if fetch:

            result = cursor.fetchall()
            return result

        conn.commit()

        return True

    except Exception as e:

        if conn:
            conn.rollback()

        st.error(f"Database Error: {e}")

        return None

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()


# ==========================================
# 5. CREATE - INSERT CROP RECORD
# ==========================================

def insert_crop(
    crop_name, season, nitrogen, phosphorus,
    potassium, temperature, humidity, ph, rainfall
):

    query = """
    INSERT INTO crops
    (crop_name, season, nitrogen, phosphorus,
     potassium, temperature, humidity, ph, rainfall)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        crop_name, season, nitrogen, phosphorus,
        potassium, temperature, humidity, ph, rainfall
    )

    return execute_query(query, values)


# ==========================================
# 6. READ - DISPLAY ALL CROP RECORDS
# ==========================================

def display_crops():

    query = "SELECT * FROM crops ORDER BY id"

    return execute_query(query, fetch=True)


# ==========================================
# 7. SEARCH - SEARCH CROP RECORDS
# ==========================================

def search_crop(search_type, search_value):

    allowed_columns = {
        "Crop Name": "crop_name",
        "Season": "season",
        "ID": "id"
    }

    column = allowed_columns[search_type]

    if search_type == "ID":

        try:
            value = int(search_value)

        except ValueError:
            return []

        query = f"SELECT * FROM crops WHERE {column} = ?"

    else:

        value = "%" + search_value + "%"

        query = f"SELECT * FROM crops WHERE {column} LIKE ?"

    return execute_query(
        query,
        (value,),
        fetch=True
    )


# ==========================================
# 8. UPDATE - MODIFY CROP RECORD
# ==========================================

def update_crop(
    crop_id, crop_name, season, nitrogen,
    phosphorus, potassium, temperature,
    humidity, ph, rainfall
):

    query = """
    UPDATE crops
    SET crop_name = ?,
        season = ?,
        nitrogen = ?,
        phosphorus = ?,
        potassium = ?,
        temperature = ?,
        humidity = ?,
        ph = ?,
        rainfall = ?
    WHERE id = ?
    """

    values = (
        crop_name, season, nitrogen, phosphorus,
        potassium, temperature, humidity, ph,
        rainfall, crop_id
    )

    return execute_query(query, values)


# ==========================================
# 9. DELETE - REMOVE CROP RECORD
# ==========================================

def delete_crop(crop_id):

    query = "DELETE FROM crops WHERE id = ?"

    return execute_query(query, (crop_id,))


# ==========================================
# 10. INPUT VALIDATION
# ==========================================

def valid_crop_data(name, season, values):

    if not name.strip():

        st.error("Please enter a crop name.")
        return False

    if not season.strip():

        st.error("Please select a season.")
        return False

    # Check negative values
    if any(value < 0 for value in values):

        st.error("Crop parameter values cannot be negative.")
        return False

    # Correct soil pH validation
    if not 0 <= values[6] <= 14:

        st.error("Soil pH must be between 0 and 14.")
        return False

    # Correct humidity validation
    # values[4] represents humidity
    if not 0 <= values[4] <= 100:

        st.error("Humidity must be between 0 and 100.")
        return False

    return True


# ==========================================
# 11. SIDEBAR NAVIGATION
# ==========================================

menu = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Create Crop",
        "View Crops",
        "Search Crops",
        "Update Crop",
        "Delete Crop"
    ]
)


# ==========================================
# 12. HOME PAGE
# ==========================================

if menu == "Home":

    st.header("🏠 Welcome to Crop Management System")

    st.write("""
    This application helps users manage crop information
    using SQLite and MySQL databases.

    **Available Operations:**

    - Create new crop records
    - View all crop records
    - Search crop details
    - Update existing crop information
    - Delete crop records
    """)

    records = display_crops()

    if records is not None:

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Total Crop Records",
                len(records)
            )

        with col2:

            st.metric(
                "Selected Database",
                database
            )


# ==========================================
# 13. CREATE CROP PAGE
# ==========================================

elif menu == "Create Crop":

    st.header("➕ Add New Crop")

    with st.form("create_form"):

        crop_name = st.text_input("Crop Name")

        season = st.selectbox(
            "Season",
            ["Kharif", "Rabi", "Summer", "Winter"]
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            nitrogen = st.number_input(
                "Nitrogen", min_value=0.0
            )

            phosphorus = st.number_input(
                "Phosphorus", min_value=0.0
            )

            potassium = st.number_input(
                "Potassium", min_value=0.0
            )

        with col2:

            temperature = st.number_input(
                "Temperature", min_value=0.0
            )

            humidity = st.number_input(
                "Humidity",
                min_value=0.0,
                max_value=100.0
            )

            rainfall = st.number_input(
                "Rainfall", min_value=0.0
            )

        with col3:

            ph = st.number_input(
                "Soil pH",
                min_value=0.0,
                max_value=14.0,
                value=6.5
            )

        submitted = st.form_submit_button("Add Crop")

        if submitted:

            values = [
                nitrogen, phosphorus, potassium,
                temperature, humidity, rainfall, ph
            ]

            if valid_crop_data(crop_name, season, values):

                result = insert_crop(
                    crop_name,
                    season,
                    nitrogen,
                    phosphorus,
                    potassium,
                    temperature,
                    humidity,
                    ph,
                    rainfall
                )

                if result:

                    st.success(
                        "Crop record added successfully!"
                    )


# ==========================================
# 14. READ - VIEW CROPS PAGE
# ==========================================

elif menu == "View Crops":

    st.header("📋 All Crop Records")

    records = display_crops()

    if records is not None:

        if records:

            df = pd.DataFrame(
                [dict(row) for row in records]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"Total records: {len(df)}"
            )

        else:

            st.warning("No crop records found.")


# ==========================================
# 15. SEARCH CROPS PAGE
# ==========================================

elif menu == "Search Crops":

    st.header("🔍 Search Crop Records")

    search_type = st.selectbox(
        "Search By",
        ["Crop Name", "Season", "ID"]
    )

    search_value = st.text_input(
        "Enter Search Value"
    )

    if st.button("Search"):

        if search_value.strip():

            records = search_crop(
                search_type,
                search_value
            )

            if records is not None and records:

                df = pd.DataFrame(
                    [dict(row) for row in records]
                )

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            elif records is not None:

                st.warning("No matching records found.")

        else:

            st.warning("Please enter a search value.")


# ==========================================
# 16. UPDATE CROP PAGE
# ==========================================

elif menu == "Update Crop":

    st.header("✏️ Update Crop Details")

    records = display_crops()

    if records is not None and records:

        crop_ids = [
            row["id"] for row in records
        ]

        selected_id = st.selectbox(
            "Select Crop ID",
            crop_ids
        )

        selected = next(
            row for row in records
            if row["id"] == selected_id
        )

        with st.form("update_form"):

            crop_name = st.text_input(
                "Crop Name",
                value=selected["crop_name"]
            )

            seasons = [
                "Kharif", "Rabi", "Summer", "Winter"
            ]

            current_season = selected["season"]

            season_index = (
                seasons.index(current_season)
                if current_season in seasons
                else 0
            )

            season = st.selectbox(
                "Season",
                seasons,
                index=season_index
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                nitrogen = st.number_input(
                    "Nitrogen",
                    min_value=0.0,
                    value=float(selected["nitrogen"])
                )

                phosphorus = st.number_input(
                    "Phosphorus",
                    min_value=0.0,
                    value=float(selected["phosphorus"])
                )

                potassium = st.number_input(
                    "Potassium",
                    min_value=0.0,
                    value=float(selected["potassium"])
                )

            with col2:

                temperature = st.number_input(
                    "Temperature",
                    min_value=0.0,
                    value=float(selected["temperature"])
                )

                humidity = st.number_input(
                    "Humidity",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(selected["humidity"])
                )

                rainfall = st.number_input(
                    "Rainfall",
                    min_value=0.0,
                    value=float(selected["rainfall"])
                )

            with col3:

                ph = st.number_input(
                    "Soil pH",
                    min_value=0.0,
                    max_value=14.0,
                    value=float(selected["ph"])
                )

            submitted = st.form_submit_button(
                "Update Crop"
            )

            if submitted:

                values = [
                    nitrogen, phosphorus, potassium,
                    temperature, humidity, rainfall, ph
                ]

                if valid_crop_data(crop_name, season, values):

                    result = update_crop(
                        selected_id,
                        crop_name,
                        season,
                        nitrogen,
                        phosphorus,
                        potassium,
                        temperature,
                        humidity,
                        ph,
                        rainfall
                    )

                    if result:

                        st.success(
                            "Crop updated successfully!"
                        )

    elif records is not None:

        st.warning(
            "No crop records available to update."
        )


# ==========================================
# 17. DELETE CROP PAGE
# ==========================================

elif menu == "Delete Crop":

    st.header("🗑️ Delete Crop Record")

    records = display_crops()

    if records is not None and records:

        crop_ids = [
            row["id"] for row in records
        ]

        selected_id = st.selectbox(
            "Select Crop ID to Delete",
            crop_ids
        )

        selected = next(
            row for row in records
            if row["id"] == selected_id
        )

        st.write("Selected Crop Details")

        st.dataframe(
            pd.DataFrame([dict(selected)]),
            use_container_width=True,
            hide_index=True
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this record."
        )

        if st.button("Delete Crop", type="primary"):

            if confirm:

                result = delete_crop(selected_id)

                if result:

                    st.success(
                        "Crop record deleted successfully!"
                    )

            else:

                st.warning(
                    "Please confirm before deleting."
                )

    elif records is not None:

        st.warning(
            "No records available to delete."
        )
