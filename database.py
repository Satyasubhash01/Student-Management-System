
import pyodbc

def get_connection():
    try:
        connection = pyodbc.connect(
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=localhost\\SQLEXPRESS;"
            "DATABASE=StudentManagementDB;"
            "Trusted_Connection=yes;"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        )

        return connection

    except Exception as e:
        print("Database connection failed:", e)
        return None


# Test database connection
if __name__ == "__main__":
    connection = get_connection()

    if connection:
        print("Database connected successfully!")

        connection.close()
