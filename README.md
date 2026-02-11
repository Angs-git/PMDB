# 🏢 Property Master Data Builder (PMDB)

A full-stack web application for consolidating multiple Excel files containing property and owner information into a single clean master database.

## 🚀 Features

- **Excel File Upload**: Drag-and-drop interface for uploading property data
- **Auto Column Detection**: Automatically detects and suggests column mappings
- **Data Normalization**: Cleans phone numbers, emails, and dates
- **Duplicate Detection**: Merges duplicate properties across multiple files
- **Search & Filter**: Quick search across customers and properties
- **Export to Excel**: Download cleaned master data in Excel format
- **Master Database**: Unified view of all properties and customers

## 🛠️ Tech Stack

**Backend:**
- Django 5.x
- Django REST Framework
- Pandas (Excel processing)
- SQLite database

**Frontend:**
- React 18
- Axios
- Modern CSS

## 📋 Prerequisites

- Python 3.8+
- Node.js 14+
- pip
- npm

## 🔧 Installation

### Backend Setup

```bash
# Navigate to backend directory
cd config

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install django djangorestframework django-cors-headers pandas openpyxl

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start Django server
python manage.py runserver
```

The backend will run at `http://localhost:8000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd pmdb-frontend

# Install dependencies
npm install axios

# Start React app
npm start
```

The frontend will run at `http://localhost:3000` (or `http://localhost:5173` if using Vite)

## 📖 Usage

1. **Upload File**: Drag and drop an Excel file or click to browse
2. **Map Columns**: Confirm or adjust the auto-detected column mappings
   - Required: Project, Unit
   - Optional: Name, Phone, Email, Nationality, Property Type, Registration Date
3. **Process Data**: Click "Process Data" to import into the master database
4. **View & Search**: Browse all customers and properties, use search to filter
5. **Export**: Download cleaned data as Excel files

## 📁 Project Structure

```
pmdb_project/
├── config/                    # Django backend
│   ├── api/                  # API application
│   │   ├── models.py         # Database models
│   │   ├── views.py          # API endpoints
│   │   ├── urls.py           # URL routing
│   │   └── utils.py          # Utility functions
│   ├── config/               # Django settings
│   ├── media/                # Uploaded files
│   └── manage.py
│
└── pmdb-frontend/            # React frontend
    ├── src/
    │   ├── components/       # React components
    │   │   ├── FileUpload.jsx
    │   │   ├── ColumnMapping.jsx
    │   │   └── MasterDataView.jsx
    │   ├── App.js
    │   └── App.css
    └── package.json
```

## 🔌 API Endpoints

- `POST /api/upload/` - Upload Excel file and detect columns
- `POST /api/process/` - Process file with column mappings
- `GET /api/customers/` - Get list of customers (with search)
- `GET /api/properties/` - Get list of properties (with search)
- `GET /api/export/?type=customers|properties|all` - Export data to Excel
- `GET /api/stats/` - Get database statistics

## 🎯 Data Schema

**Customer:**
- customer_id (unique)
- name
- phone (nullable)
- email (nullable)
- nationality (nullable)

**Property:**
- customer (foreign key)
- project
- unit
- property_type (nullable)
- registration_date (nullable)

**UploadedFile:**
- filename
- file
- status (pending/processing/completed/failed)
- row_count
- processed_count

## 🧪 Duplicate Detection Rules

- **Customers**: Same project name = same customer (project-level grouping)
- **Properties**: Same customer + same project + same unit = duplicate property

## 📝 License

This project is for internal use.


## 🙏 Acknowledgments

- Django & Django REST Framework
- React
- Pandas for Excel processing