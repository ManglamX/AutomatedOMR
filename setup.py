"""
Setup script for the Automated OMR Evaluation System.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def create_directories():
    """Create necessary directories."""
    directories = [
        "uploads",
        "uploads/processed",
        "data/models",
        "logs",
        "output"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies."""
    return run_command("pip install -r requirements.txt", "Installing Python dependencies")

def initialize_database():
    """Initialize the database."""
    return run_command("python src/utils/init_db.py", "Initializing database")

def train_model():
    """Train the ML model."""
    print("🔄 Training ML model...")
    print("This may take a few minutes...")
    return run_command("python src/utils/train_model.py", "Training ML model")

def create_env_file():
    """Create .env file from template."""
    if not os.path.exists(".env"):
        if os.path.exists("env.example"):
            shutil.copy("env.example", ".env")
            print("✅ Created .env file from template")
            print("⚠️  Please edit .env file with your configuration")
        else:
            print("⚠️  env.example not found, creating basic .env file")
            with open(".env", "w") as f:
                f.write("""# Basic configuration
DATABASE_URL=sqlite:///omr_evaluation.db
UPLOAD_FOLDER=./uploads
MAX_FILE_SIZE=10485760
API_HOST=0.0.0.0
API_PORT=5000
API_DEBUG=True
DASHBOARD_PORT=8501
API_BASE_URL=http://localhost:5000/api
SECRET_KEY=dev-secret-key-change-in-production
""")
    else:
        print("✅ .env file already exists")

def run_tests():
    """Run the test suite."""
    return run_command("python -m pytest tests/ -v", "Running tests")

def main():
    """Main setup function."""
    print("🚀 Setting up Automated OMR Evaluation System")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Create environment file
    print("\n⚙️ Setting up configuration...")
    create_env_file()
    
    # Initialize database
    print("\n🗄️ Setting up database...")
    if not initialize_database():
        print("❌ Failed to initialize database")
        sys.exit(1)
    
    # Train model (optional)
    print("\n🤖 Training ML model...")
    print("This step is optional but recommended for better accuracy")
    response = input("Do you want to train the model now? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        if not train_model():
            print("⚠️  Model training failed, but you can run it later with: python src/utils/train_model.py")
    else:
        print("⏭️  Skipping model training")
        print("You can train the model later with: python src/utils/train_model.py")
    
    # Run tests
    print("\n🧪 Running tests...")
    response = input("Do you want to run tests now? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        if not run_tests():
            print("⚠️  Some tests failed, but the system should still work")
    else:
        print("⏭️  Skipping tests")
        print("You can run tests later with: python -m pytest tests/ -v")
    
    # Final instructions
    print("\n🎉 Setup completed successfully!")
    print("=" * 50)
    print("Next steps:")
    print("1. Edit .env file with your configuration")
    print("2. Start the API server: python run_api.py")
    print("3. Start the dashboard: python run_dashboard.py")
    print("4. Open http://localhost:8501 in your browser")
    print("\nFor more information, see docs/INSTALLATION.md and docs/USER_GUIDE.md")

if __name__ == "__main__":
    main()
