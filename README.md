# 🎓 Student Management System

A web-based Student Management System developed using **Python, Streamlit, and Microsoft SQL Server**. This application provides an interactive interface to manage student information efficiently with database integration.

## 🚀 Features

- **Dashboard:** Displays total student count and department statistics.
- **Add Student:** Register students with personal and academic details.
- **View Students:** Display all registered student records.
- **Search Students:** Search students by name, email, or department.
- **Database Integration:** Store and retrieve student records using Microsoft SQL Server.

## 🛠️ Technologies Used

- Python 3.9
- Streamlit
- Microsoft SQL Server
- SQL
- PyODBC
- Pandas
- Visual Studio Code

## 📂 Project Structure

```text
StudentManagementSystem/
│
├── app.py
├── database.py
└── requirements.txt
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd StudentManagementSystem
```

### 3. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 4. Configure the database

Create a Microsoft SQL Server database named `StudentManagementDB` and execute the SQL table creation script.

Update the server and database configuration in `database.py` according to your SQL Server installation.

### 5. Run the application

```bash
py -m streamlit run app.py
```

The application will open in your browser at:

`http://localhost:8501`

## 🎯 Project Objective

The main objective of this project is to simplify student record management through a Python-based web application integrated with a relational SQL database.

## 👨‍💻 Developed With

Python | Streamlit | Microsoft SQL Server
