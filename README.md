# CloudVault

A modern, secure personal cloud storage web application inspired by Google Drive and Dropbox. Built with React, FastAPI, PostgreSQL, and MinIO.

## Features

- **User Authentication**: Secure registration, login, and JWT-based authentication
- **File Management**: Upload, download, rename, delete, and search files
- **Folder Management**: Create, rename, delete folders with hierarchical navigation
- **Storage Stats**: Real-time storage usage tracking and file statistics
- **Modern UI**: Clean, responsive interface with drag-and-drop file upload
- **Security**: User-specific file access, password hashing, and secure token handling

## Tech Stack

### Frontend
- React.js with TypeScript
- Tailwind CSS for styling
- React Router for navigation
- Axios for API calls
- Lucide React for icons

### Backend
- FastAPI (Python)
- SQLAlchemy for ORM
- PostgreSQL for database
- MinIO for object storage
- JWT for authentication
- Pydantic for validation

### Infrastructure
- Docker and Docker Compose
- PostgreSQL database
- MinIO S3-compatible storage

## Project Structure

```
cloudvault/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic (MinIO)
│   │   ├── core/          # Security and dependencies
│   │   ├── database/      # Database configuration
│   │   └── main.py        # FastAPI application
│   ├── tests/             # Backend tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── layouts/       # Layout components
│   │   ├── services/      # API service layer
│   │   ├── hooks/         # Custom React hooks
│   │   └── types/         # TypeScript types
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## Setup Instructions

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ and npm
- Python 3.9+

### 1. Clone the Repository

```bash
git clone <repository-url>
cd cloudvault
```

### 2. Configure Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your preferred settings:

```env
# Database
DATABASE_URL=postgresql://cloudvault:cloudvault_password@localhost:5432/cloudvault

# JWT
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# MinIO
MINIO_ENDPOINT=localhost
MINIO_PORT=9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=cloudvault
MINIO_SECURE=false

# CORS
FRONTEND_URL=http://localhost:5173
```

### 3. Start Infrastructure Services

Start PostgreSQL and MinIO using Docker Compose:

```bash
docker-compose up -d
```

Verify services are running:
- PostgreSQL: `localhost:5432`
- MinIO API: `http://localhost:9000`
- MinIO Console: `http://localhost:9001`

### 4. Set Up Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Unix/MacOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### 5. Set Up Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Running Tests

### Backend Tests

```bash
cd backend
pytest
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

## API Documentation

### Authentication

#### Register
- **POST** `/auth/register`
- Body: `{"name": string, "email": string, "password": string}`
- Response: User object

#### Login
- **POST** `/auth/login`
- Body: `{"email": string, "password": string}`
- Response: `{"access_token": string, "token_type": "bearer"}`

#### Get Current User
- **GET** `/auth/me`
- Headers: `Authorization: Bearer <token>`
- Response: User object

### Files

#### Upload File
- **POST** `/files/upload`
- Headers: `Authorization: Bearer <token>`
- Body: `multipart/form-data` with `file` and optional `folder_id`
- Response: File object

#### Get Files
- **GET** `/files`
- Headers: `Authorization: Bearer <token>`
- Query params: `folder_id`, `search`, `sort_by`, `sort_order`
- Response: Array of File objects

#### Get File
- **GET** `/files/{file_id}`
- Headers: `Authorization: Bearer <token>`
- Response: File object

#### Download File
- **GET** `/files/{file_id}/download`
- Headers: `Authorization: Bearer <token>`
- Response: File download

#### Update File
- **PATCH** `/files/{file_id}`
- Headers: `Authorization: Bearer <token>`
- Body: `{"original_filename": string}`
- Response: Updated File object

#### Delete File
- **DELETE** `/files/{file_id}`
- Headers: `Authorization: Bearer <token>`
- Response: 204 No Content

### Folders

#### Create Folder
- **POST** `/folders`
- Headers: `Authorization: Bearer <token>`
- Body: `{"name": string, "parent_folder_id": number}`
- Response: Folder object

#### Get Folders
- **GET** `/folders`
- Headers: `Authorization: Bearer <token>`
- Query params: `parent_folder_id`
- Response: Array of Folder objects

#### Get Folder
- **GET** `/folders/{folder_id}`
- Headers: `Authorization: Bearer <token>`
- Response: Folder object

#### Update Folder
- **PATCH** `/folders/{folder_id}`
- Headers: `Authorization: Bearer <token>`
- Body: `{"name": string}`
- Response: Updated Folder object

#### Delete Folder
- **DELETE** `/folders/{folder_id}`
- Headers: `Authorization: Bearer <token>`
- Response: 204 No Content

### Dashboard

#### Get Stats
- **GET** `/dashboard/stats`
- Headers: `Authorization: Bearer <token>`
- Response: `{"total_storage_used": number, "total_files": number, "total_folders": number}`

## Security Features

- **Password Hashing**: All passwords are hashed using bcrypt
- **JWT Authentication**: Secure token-based authentication
- **User Isolation**: Users can only access their own files and folders
- **File Validation**: File type and size validation on upload
- **CORS Protection**: Configured CORS for frontend-backend communication
- **Environment Variables**: Sensitive data stored in environment variables

## Supported File Types

- PDF (`.pdf`)
- Word Documents (`.docx`)
- Text Files (`.txt`)
- Images (`.png`, `.jpg`, `.jpeg`)
- Videos (`.mp4`)
- Archives (`.zip`)

## File Size Limits

- Maximum file size: 100 MB
- Default storage quota: 100 GB per user

## Development

### Adding New Features

1. **Backend**: Add new endpoints in `backend/app/api/`
2. **Frontend**: Add new pages in `frontend/src/pages/`
3. **Database**: Update models in `backend/app/models/`
4. **Tests**: Add tests in `backend/tests/`

### Code Style

- Backend: Follow PEP 8 guidelines
- Frontend: Use ESLint and Prettier (recommended)
- Commit messages: Use conventional commits

## Troubleshooting

### Backend won't start
- Ensure PostgreSQL and MinIO are running: `docker-compose ps`
- Check DATABASE_URL in `.env`
- Verify port 8000 is not in use

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS settings in `backend/app/main.py`
- Verify FRONTEND_URL in `.env`

### MinIO connection issues
- Check MinIO is running: `docker-compose logs minio`
- Verify MINIO_ENDPOINT and MINIO_PORT in `.env`
- Access MinIO console at `http://localhost:9001` to verify

### File upload fails
- Check file size (max 100 MB)
- Verify file type is supported
- Check MinIO bucket exists and is accessible

## License

This project is licensed under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
