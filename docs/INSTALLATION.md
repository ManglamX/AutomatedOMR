# Installation Guide

This guide will help you install and set up the Automated OMR Evaluation System.

## Prerequisites

Before installing the system, ensure you have the following installed:

- **Python 3.8 or higher**
- **Git** (for cloning the repository)
- **Docker** (optional, for containerized deployment)

### System Requirements

- **RAM**: Minimum 4GB, Recommended 8GB+
- **Storage**: At least 2GB free space
- **CPU**: Multi-core processor recommended
- **OS**: Windows 10+, macOS 10.14+, or Linux

## Installation Methods

### Method 1: Direct Installation (Recommended for Development)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AutomatedOMR
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example environment file
   cp env.example .env
   
   # Edit .env file with your configuration
   # At minimum, set your database URL and secret key
   ```

5. **Initialize the database**
   ```bash
   python src/utils/init_db.py
   ```

6. **Train the ML model (optional)**
   ```bash
   python src/utils/train_model.py
   ```

### Method 2: Docker Installation (Recommended for Production)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AutomatedOMR
   ```

2. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env file with your configuration
   ```

3. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

   This will start:
   - PostgreSQL database
   - Redis cache
   - OMR API server
   - OMR Dashboard

## Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Database Configuration
DATABASE_URL=sqlite:///omr_evaluation.db
# For PostgreSQL: postgresql://username:password@localhost/omr_db

# File Upload Configuration
UPLOAD_FOLDER=./uploads
MAX_FILE_SIZE=10485760

# API Configuration
API_HOST=0.0.0.0
API_PORT=5000
API_DEBUG=True

# Dashboard Configuration
DASHBOARD_PORT=8501
API_BASE_URL=http://localhost:5000/api

# Security
SECRET_KEY=39c1df68323eef9bd07e9081cecddd01ef4224f562ed6b5ec390542b0ec4985d
```

### Database Setup

#### SQLite (Default)
No additional setup required. The database file will be created automatically.

#### PostgreSQL (Recommended for Production)
1. Install PostgreSQL
2. Create a database:
   ```sql
   CREATE DATABASE omr_db;
   CREATE USER omr_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE omr_db TO omr_user;
   ```
3. Update `DATABASE_URL` in your `.env` file

## Running the Application

### Start the API Server
```bash
python run_api.py
```
The API will be available at `http://localhost:5000`

### Start the Dashboard
```bash
python run_dashboard.py
```
The dashboard will be available at `http://localhost:8501`

### Using Docker
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Verification

### Test the Installation

1. **Check API Health**
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Access the Dashboard**
   Open `http://localhost:8501` in your browser

3. **Test Image Processing**
   ```bash
   python src/utils/process_sample.py --image "Set A/Img1.jpeg"
   ```

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure you're in the correct virtual environment
   - Check that all dependencies are installed: `pip install -r requirements.txt`

2. **Database Connection Issues**
   - Verify your `DATABASE_URL` is correct
   - For PostgreSQL, ensure the database exists and credentials are correct

3. **Image Processing Errors**
   - Ensure OpenCV is properly installed
   - Check that image files are in supported formats (JPG, PNG)

4. **Port Already in Use**
   - Change the port in your `.env` file
   - Kill the process using the port: `lsof -ti:5000 | xargs kill -9`

### Getting Help

- Check the logs in the `logs/` directory
- Review the API documentation at `http://localhost:5000/api/health`
- Check the dashboard for error messages

## Next Steps

After successful installation:

1. **Upload Sample Data**: Use the dashboard to upload OMR sheets
2. **Configure Answer Keys**: Set up answer keys for your exams
3. **Train Models**: Use the training script to improve accuracy
4. **Monitor Performance**: Check the statistics dashboard

## Uninstallation

### Direct Installation
```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv

# Remove project directory
rm -rf AutomatedOMR
```

### Docker Installation
```bash
# Stop and remove containers
docker-compose down

# Remove images
docker-compose down --rmi all

# Remove volumes (WARNING: This will delete all data)
docker-compose down -v
```
