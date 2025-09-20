# User Guide

This guide explains how to use the Automated OMR Evaluation System.

## Getting Started

### Accessing the System

1. **Open your web browser**
2. **Navigate to the dashboard URL**: `http://localhost:8501`
3. **You should see the OMR Evaluation System dashboard**

### First Time Setup

1. **Create an Exam**
   - Go to the Settings page
   - Click "Create New Exam"
   - Fill in exam details (name, date, subjects)
   - Upload or configure answer keys

2. **Upload Sample OMR Sheets**
   - Go to the Upload page
   - Select an exam
   - Upload OMR sheet images
   - Monitor processing status

## Using the Dashboard

### Navigation

The dashboard has five main sections:

- **🏠 Home**: Overview and recent activity
- **📤 Upload OMR**: Upload and process OMR sheets
- **📊 View Results**: Browse and analyze results
- **📈 Statistics**: Performance analytics
- **⚙️ Settings**: System configuration

### Uploading OMR Sheets

1. **Navigate to Upload OMR page**
2. **Select an exam** from the dropdown
3. **Enter student information**:
   - Student ID (required)
   - Student Name (optional)
4. **Choose an image file**:
   - Supported formats: JPG, JPEG, PNG
   - Maximum size: 10MB
   - Ensure image is clear and well-lit
5. **Click "Process OMR Sheet"**
6. **Wait for processing** (usually takes 5-10 seconds)
7. **View results** when processing is complete

### Viewing Results

#### Browse All Results
1. **Go to View Results page**
2. **Use filters** to narrow down results:
   - Filter by exam
   - Filter by status
   - Search by student ID/name
3. **Click on a result** to view details

#### Detailed View
For each OMR sheet, you can see:
- **Basic Information**: Student details, processing status
- **Scores**: Total score, subject-wise breakdown
- **Images**: Original and processed images
- **Confidence**: Processing confidence score

#### Export Results
- **Individual Reports**: Click "Download Report" for a specific sheet
- **Bulk Export**: Use the Statistics page to export all results

### Understanding Scores

#### Score Breakdown
- **Total Score**: Sum of all correct answers
- **Percentage**: (Total Score / Total Questions) × 100
- **Subject-wise Scores**: Individual scores for each subject
- **Confidence Score**: System's confidence in the results (0-1)

#### Score Interpretation
- **High Confidence (>0.8)**: Results are very reliable
- **Medium Confidence (0.5-0.8)**: Results are generally reliable
- **Low Confidence (<0.5)**: Results may need manual review

### Statistics and Analytics

#### Overview Metrics
- **Total Exams**: Number of exams in the system
- **Processed Sheets**: Number of successfully processed sheets
- **Average Score**: Overall performance across all sheets

#### Detailed Analytics
- **Score Distribution**: Histogram showing score ranges
- **Subject Performance**: Average scores by subject
- **Processing Statistics**: Success rates and error analysis

## Best Practices

### Image Quality
- **Use high-resolution images** (minimum 300 DPI)
- **Ensure good lighting** with minimal shadows
- **Keep the sheet flat** and avoid wrinkles
- **Avoid blurry or tilted images**

### Marking Guidelines
- **Use dark, solid marks** (pencil or pen)
- **Fill bubbles completely** without going outside
- **Avoid multiple marks** for the same question
- **Erase completely** if changing answers

### System Performance
- **Process sheets in batches** for better efficiency
- **Monitor system resources** during large uploads
- **Review low-confidence results** manually
- **Keep the system updated** for best performance

## Troubleshooting

### Common Issues

#### Upload Problems
- **File too large**: Reduce image size or resolution
- **Unsupported format**: Convert to JPG or PNG
- **Upload fails**: Check internet connection and try again

#### Processing Errors
- **No bubbles detected**: Check image quality and lighting
- **Low confidence scores**: Verify marking quality
- **Incorrect answers**: Review answer key configuration

#### Display Issues
- **Dashboard not loading**: Check if API server is running
- **Images not showing**: Verify file permissions
- **Slow performance**: Check system resources

### Getting Help

1. **Check the logs** in the logs directory
2. **Review error messages** in the dashboard
3. **Verify configuration** in the Settings page
4. **Contact support** if issues persist

## Advanced Features

### Batch Processing
- **Upload multiple files** at once
- **Monitor progress** in real-time
- **Download batch results** as CSV

### Custom Answer Keys
- **Upload Excel files** with answer keys
- **Support multiple exam formats**
- **Validate answer key format**

### API Integration
- **Use REST API** for custom integrations
- **Access programmatically** from other systems
- **Automate processing workflows**

## Security Considerations

### Data Protection
- **Student information** is stored securely
- **Images are encrypted** at rest
- **Access logs** are maintained for audit

### User Access
- **Role-based permissions** (if implemented)
- **Secure authentication** (if enabled)
- **Session management** for security

## Performance Optimization

### System Tuning
- **Adjust processing parameters** in Settings
- **Monitor resource usage** during peak times
- **Scale horizontally** for large volumes

### Image Optimization
- **Pre-process images** before upload
- **Use consistent formats** and sizes
- **Batch similar images** together

## Support and Maintenance

### Regular Maintenance
- **Backup database** regularly
- **Clean up old files** periodically
- **Update system** when new versions are available

### Monitoring
- **Check system health** regularly
- **Monitor processing accuracy**
- **Review error logs** for issues

### Updates
- **Keep dependencies updated**
- **Apply security patches** promptly
- **Test new features** before production use
