# Automated OMR Evaluation Scoring System

A comprehensive solution for automated evaluation of Optical Mark Recognition (OMR) sheets with multi-format support, real-time processing, and intelligent scoring capabilities.

## 📋 Project Overview

This system automates the evaluation process of OMR sheets used in educational assessments, providing accurate, fast, and scalable scoring with minimal manual intervention. The solution supports multiple OMR sheet formats, handles various marking styles, and delivers results through an intuitive web interface.

## 🎯 Key Features

- **Multi-Format OMR Recognition**: Support for various OMR sheet layouts and designs
- **Intelligent Bubble Detection**: Advanced ML-based classification of filled vs unfilled bubbles
- **Subject-wise Scoring**: Automatic parsing and scoring across multiple subjects (5 subjects, 20 questions each)
- **Real-time Processing**: Fast evaluation with immediate results
- **Error Tolerance**: Robust handling of imperfect markings and edge cases
- **Batch Processing**: Efficient handling of large volumes of sheets
- **Online Dashboard**: Web-based interface for evaluators and administrators
- **Audit Trail**: Complete tracking of evaluation process for transparency

## 🏗️ System Architecture

### Core Technologies
- **Backend**: Python with Flask/FastAPI
- **Image Processing**: OpenCV for preprocessing and bubble detection
- **Machine Learning**: scikit-learn/TensorFlow for bubble classification
- **Frontend**: Streamlit for MVP, expandable to React/Vue.js
- **Database**: PostgreSQL/SQLite for data storage
- **Deployment**: Docker containers with cloud readiness

### System Components
1. **Image Capture Module**: Mobile-friendly upload system
2. **Preprocessing Engine**: Automatic cropping, skew correction, binarization
3. **Bubble Detection**: Contour filtering and Hough transforms
4. **Classification Engine**: ML models for bubble state detection
5. **Scoring Engine**: Answer matching and subject-wise calculation
6. **Results Dashboard**: Web interface for results and reporting
7. **Storage System**: Secure data persistence and audit trails

## 🚀 Development Roadmap

### Phase 1: Foundation & Core Development
- [ ] Project setup and environment configuration
- [ ] Basic image preprocessing pipeline
- [ ] OMR sheet template detection and alignment
- [ ] Bubble detection algorithm implementation
- [ ] Database schema design and implementation

### Phase 2: Machine Learning Integration
- [ ] Training data collection and preparation
- [ ] ML model development for bubble classification
- [ ] Model validation and optimization
- [ ] Confidence scoring implementation
- [ ] Edge case handling (multiple markings, poor quality)

### Phase 3: Scoring & Results Engine
- [ ] Answer key management system
- [ ] Subject-wise parsing logic
- [ ] Score calculation and aggregation
- [ ] Results storage and retrieval
- [ ] Error handling and validation

### Phase 4: User Interface & Dashboard
- [ ] Web-based upload interface
- [ ] Results dashboard development
- [ ] Report generation and export
- [ ] Admin panel for system management
- [ ] Mobile-responsive design

### Phase 5: Testing & Optimization
- [ ] Unit testing implementation
- [ ] Integration testing
- [ ] Performance optimization
- [ ] Stress testing with large datasets
- [ ] User acceptance testing

### Phase 6: Deployment & Scaling
- [ ] Docker containerization
- [ ] Cloud deployment configuration
- [ ] Monitoring and logging setup
- [ ] Documentation and user guides
- [ ] Production deployment

## 📊 Datasets

### Training and Testing Data
The project includes two comprehensive datasets for development and testing:

- **SET A**: Collection of OMR bubble sheet images representing one exam format/layout
- **SET B**: Collection of OMR bubble sheet images representing an alternative exam format/layout
- **Key (Set A and B).xlsx**: Excel file containing the correct answer keys for both datasets

These datasets serve multiple purposes:
- **Model Training**: Training ML algorithms for bubble detection and classification
- **Algorithm Validation**: Testing accuracy and performance of OMR processing
- **Format Adaptation**: Ensuring the system works with different OMR sheet layouts
- **Quality Assurance**: Benchmarking system performance against known correct answers

### Dataset Usage
- Use SET A and SET B images for training the bubble detection and classification models
- Reference the Excel answer key for automated scoring validation
- Test system accuracy by comparing processed results against the provided answer keys
- Validate edge cases and error handling using the diverse image samples

## 📁 Project Structure

```
AutomatedOMR/
├── src/
│   ├── preprocessing/          # Image preprocessing modules
│   ├── detection/             # Bubble detection algorithms
│   ├── classification/        # ML models for bubble classification
│   ├── scoring/              # Answer matching and scoring logic
│   ├── api/                  # Backend API endpoints
│   ├── dashboard/            # Frontend web interface
│   └── utils/                # Utility functions and helpers
├── data/
│   ├── samples/              # Sample OMR sheets for testing
│   ├── SET_A/               # Dataset A: OMR bubble sheet images
│   ├── SET_B/               # Dataset B: OMR bubble sheet images
│   ├── models/               # Trained ML models
│   ├── templates/            # OMR sheet templates
│   └── Key (Set A and B).xlsx # Answer keys for both datasets
├── tests/                    # Test suites
├── docs/                     # Documentation
├── config/                   # Configuration files
├── docker/                   # Docker configuration
└── requirements.txt          # Python dependencies
```

## 🚀 Quick Start Scripts

The project includes several convenient scripts for easy setup and usage:

- **`setup.py`**: Complete automated setup and installation
- **`quick_start.py`**: Start both API and dashboard with one command
- **`run_api.py`**: Start only the API server
- **`run_dashboard.py`**: Start only the dashboard
- **`src/utils/train_model.py`**: Train the ML model with your datasets
- **`src/utils/process_sample.py`**: Process sample images for testing

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- OpenCV 4.0+
- PostgreSQL 12+ (or SQLite for development)
- Docker (optional, for containerized deployment)

### Quick Start
```bash
# Clone the repository
git clone <repository-url>
cd AutomatedOMR

# Run the setup script (recommended)
python setup.py

# OR manual setup:
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python src/utils/init_db.py

# Train ML model (optional but recommended)
python src/utils/train_model.py

# Start the application
python quick_start.py
```

### Alternative: Docker Setup
```bash
# Clone the repository
git clone <repository-url>
cd AutomatedOMR

# Start with Docker Compose
docker-compose up -d

# Access the dashboard at http://localhost:8501
```

## 📊 Performance Targets

- **Processing Speed**: < 5 seconds per OMR sheet
- **Accuracy**: > 99% for well-marked sheets, > 95% for edge cases
- **Throughput**: 1000+ sheets per hour
- **Error Rate**: < 1% false positives/negatives
- **Uptime**: 99.9% availability

## 🔧 Configuration

### Environment Variables
```bash
DATABASE_URL=postgresql://user:password@localhost/omr_db
UPLOAD_FOLDER=./uploads
MAX_FILE_SIZE=10485760  # 10MB
MODEL_PATH=./data/models/bubble_classifier.pkl
```

### OMR Sheet Configuration
- **Sheet Formats**: A4, Letter size
- **Bubble Types**: Circular, oval, rectangular
- **Marking Methods**: Pencil, pen, marker
- **Quality Requirements**: Minimum 300 DPI scan resolution

## 🧪 Testing Strategy

### Test Categories
1. **Unit Tests**: Individual component testing
2. **Integration Tests**: Module interaction testing
3. **Performance Tests**: Load and stress testing
4. **Accuracy Tests**: Validation against manual evaluation
5. **User Acceptance Tests**: End-to-end workflow testing

### Test Data
- **Primary Datasets**: SET A and SET B OMR sheet image collections
- **Answer Keys**: Key (Set A and B).xlsx for validation and accuracy testing
- **Sample Sheets**: 1000+ OMR sheets across different formats
- **Edge Cases**: Poor quality, multiple markings, misaligned sheets
- **Volume Testing**: Batch processing with 10,000+ sheets

## 📈 Monitoring & Analytics

- **System Metrics**: Processing time, accuracy rates, error counts
- **User Analytics**: Upload patterns, usage statistics
- **Performance Monitoring**: Resource utilization, response times
- **Error Tracking**: Failed processing, manual interventions

## 🔒 Security & Compliance

- **Data Protection**: Secure storage of student information
- **Access Control**: Role-based permissions for different user types
- **Audit Logging**: Complete trail of all system activities
- **Privacy**: GDPR-compliant data handling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support, email support@automatedomr.com or create an issue in the repository.

## 🔄 Version History

- **v1.0.0** - Initial release with basic OMR processing
- **v1.1.0** - Added multi-format support
- **v1.2.0** - Implemented ML-based classification
- **v2.0.0** - Full web dashboard and batch processing

---

**Note**: This project is designed for educational and institutional use. Ensure compliance with local data protection regulations and institutional policies before deployment.
