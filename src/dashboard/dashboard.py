"""
Streamlit dashboard for the OMR Evaluation System.
Provides a web interface for uploading, processing, and viewing results.
"""

import streamlit as st
import requests
import pandas as pd
import json
import os
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import io

# Configure page
st.set_page_config(
    page_title="OMR Evaluation System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:5000/api')

class OMRDashboard:
    """OMR Evaluation Dashboard class."""
    
    def __init__(self):
        self.api_url = API_BASE_URL
    
    def make_api_request(self, endpoint, method='GET', data=None, files=None):
        """Make API request to backend."""
        try:
            url = f"{self.api_url}{endpoint}"
            
            if method == 'GET':
                response = requests.get(url)
            elif method == 'POST':
                if files:
                    response = requests.post(url, data=data, files=files)
                else:
                    response = requests.post(url, json=data)
            
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"API Error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            st.error(f"Connection Error: {str(e)}")
            return None
    
    def run(self):
        """Run the dashboard."""
        st.title("📊 OMR Evaluation System")
        st.markdown("---")
        
        # Sidebar navigation
        page = st.sidebar.selectbox(
            "Navigate",
            ["🏠 Home", "📤 Upload OMR", "📊 View Results", "📈 Statistics", "⚙️ Settings"]
        )
        
        if page == "🏠 Home":
            self.show_home_page()
        elif page == "📤 Upload OMR":
            self.show_upload_page()
        elif page == "📊 View Results":
            self.show_results_page()
        elif page == "📈 Statistics":
            self.show_statistics_page()
        elif page == "⚙️ Settings":
            self.show_settings_page()
    
    def show_home_page(self):
        """Display home page."""
        st.header("Welcome to OMR Evaluation System")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="Total Exams",
                value=self.get_total_exams(),
                delta=None
            )
        
        with col2:
            st.metric(
                label="Processed Sheets",
                value=self.get_processed_sheets(),
                delta=None
            )
        
        with col3:
            st.metric(
                label="Average Score",
                value=f"{self.get_average_score():.1f}%",
                delta=None
            )
        
        st.markdown("---")
        
        # Recent activity
        st.subheader("Recent Activity")
        recent_sheets = self.get_recent_sheets()
        if recent_sheets:
            df = pd.DataFrame(recent_sheets)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No recent activity found.")
    
    def show_upload_page(self):
        """Display upload page."""
        st.header("Upload OMR Sheet")
        
        # Get available exams
        exams = self.get_exams()
        if not exams:
            st.error("No exams available. Please create an exam first.")
            return
        
        exam_options = {f"{exam['name']} (ID: {exam['id']})": exam['id'] for exam in exams}
        selected_exam = st.selectbox("Select Exam", list(exam_options.keys()))
        exam_id = exam_options[selected_exam]
        
        # Student information
        col1, col2 = st.columns(2)
        with col1:
            student_id = st.text_input("Student ID", placeholder="Enter student ID")
        with col2:
            student_name = st.text_input("Student Name", placeholder="Enter student name")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Choose OMR Sheet Image",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a clear image of the OMR sheet"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded OMR Sheet", use_column_width=True)
            
            # Upload button
            if st.button("Process OMR Sheet", type="primary"):
                if not student_id:
                    st.error("Please enter a student ID")
                    return
                
                # Prepare file for upload
                files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                data = {
                    'exam_id': exam_id,
                    'student_id': student_id,
                    'student_name': student_name
                }
                
                # Show progress
                with st.spinner("Processing OMR sheet..."):
                    result = self.make_api_request('/upload', method='POST', data=data, files=files)
                
                if result:
                    st.success("OMR sheet uploaded successfully!")
                    st.info(f"Processing ID: {result['omr_sheet_id']}")
                    
                    # Auto-refresh to show results
                    if st.button("View Results"):
                        st.rerun()
    
    def show_results_page(self):
        """Display results page."""
        st.header("OMR Sheet Results")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            exams = self.get_exams()
            exam_options = {f"{exam['name']} (ID: {exam['id']})": exam['id'] for exam in exams}
            exam_options["All Exams"] = None
            selected_exam = st.selectbox("Filter by Exam", list(exam_options.keys()))
            exam_id = exam_options[selected_exam]
        
        with col2:
            status_options = ["All", "completed", "processing", "error", "uploaded"]
            selected_status = st.selectbox("Filter by Status", status_options)
            status = None if selected_status == "All" else selected_status
        
        with col3:
            search_term = st.text_input("Search Student ID/Name", placeholder="Enter search term")
        
        # Get OMR sheets
        params = {}
        if exam_id:
            params['exam_id'] = exam_id
        if status:
            params['status'] = status
        
        sheets_data = self.make_api_request('/omr-sheets', data=params)
        
        if sheets_data and 'omr_sheets' in sheets_data:
            sheets = sheets_data['omr_sheets']
            
            # Filter by search term
            if search_term:
                sheets = [s for s in sheets if search_term.lower() in 
                         (s.get('student_id', '') + s.get('student_name', '')).lower()]
            
            if sheets:
                # Display results table
                df = pd.DataFrame(sheets)
                st.dataframe(df, use_container_width=True)
                
                # Detailed view
                st.subheader("Detailed View")
                selected_sheet_id = st.selectbox(
                    "Select OMR Sheet for Details",
                    [f"ID: {s['id']} - {s['student_name']} ({s['student_id']})" for s in sheets],
                    key="sheet_selector"
                )
                
                if selected_sheet_id:
                    sheet_id = int(selected_sheet_id.split('ID: ')[1].split(' -')[0])
                    self.show_sheet_details(sheet_id)
            else:
                st.info("No OMR sheets found matching the criteria.")
        else:
            st.error("Failed to load OMR sheets.")
    
    def show_sheet_details(self, sheet_id):
        """Show detailed information for a specific OMR sheet."""
        sheet_data = self.make_api_request(f'/omr-sheets/{sheet_id}')
        
        if not sheet_data:
            st.error("Failed to load OMR sheet details.")
            return
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader(f"OMR Sheet Details - ID: {sheet_id}")
            
            # Basic information
            st.write(f"**Student ID:** {sheet_data['student_id']}")
            st.write(f"**Student Name:** {sheet_data['student_name']}")
            st.write(f"**Status:** {sheet_data['status']}")
            st.write(f"**Total Score:** {sheet_data['total_score']}")
            st.write(f"**Confidence Score:** {sheet_data['confidence_score']:.2f}" if sheet_data['confidence_score'] else "N/A")
            st.write(f"**Processing Time:** {sheet_data['processing_time']:.2f}s" if sheet_data['processing_time'] else "N/A")
            
            # Subject-wise scores
            if sheet_data['scores']:
                st.subheader("Subject-wise Scores")
                scores_df = pd.DataFrame([
                    {
                        'Subject': subject,
                        'Score': result.get('score', 0),
                        'Total': result.get('total_questions', 0),
                        'Percentage': result.get('percentage', 0),
                        'Correct': result.get('correct', 0),
                        'Incorrect': result.get('incorrect', 0)
                    }
                    for subject, result in sheet_data['scores'].items()
                ])
                st.dataframe(scores_df, use_container_width=True)
                
                # Score visualization
                if not scores_df.empty:
                    fig = px.bar(scores_df, x='Subject', y='Percentage', 
                               title="Subject-wise Performance")
                    st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Image display
            st.subheader("OMR Sheet Image")
            
            # Original image
            if st.button("Show Original Image"):
                image_url = f"{self.api_url}/omr-sheets/{sheet_id}/image?type=original"
                st.image(image_url, caption="Original Image")
            
            # Processed image
            if st.button("Show Processed Image"):
                image_url = f"{self.api_url}/omr-sheets/{sheet_id}/image?type=processed"
                st.image(image_url, caption="Processed Image")
    
    def show_statistics_page(self):
        """Display statistics page."""
        st.header("Statistics & Analytics")
        
        # Get exams for selection
        exams = self.get_exams()
        if not exams:
            st.error("No exams available.")
            return
        
        exam_options = {f"{exam['name']} (ID: {exam['id']})": exam['id'] for exam in exams}
        selected_exam = st.selectbox("Select Exam for Statistics", list(exam_options.keys()))
        exam_id = exam_options[selected_exam]
        
        # Get statistics
        stats = self.make_api_request(f'/exams/{exam_id}/statistics')
        
        if stats:
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Sheets", stats['total_sheets'])
            with col2:
                st.metric("Processed Sheets", stats['processed_sheets'])
            with col3:
                st.metric("Average Score", f"{stats['average_score']:.1f}")
            with col4:
                st.metric("Completion Rate", f"{stats['completion_rate']:.1f}%")
            
            # Score distribution
            st.subheader("Score Distribution")
            
            # Get detailed sheet data for visualization
            sheets_data = self.make_api_request(f'/omr-sheets?exam_id={exam_id}')
            
            if sheets_data and 'omr_sheets' in sheets_data:
                sheets = sheets_data['omr_sheets']
                scores = [s['total_score'] for s in sheets if s['total_score'] is not None]
                
                if scores:
                    # Histogram
                    fig = px.histogram(x=scores, nbins=20, title="Score Distribution")
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Box plot
                    fig = px.box(y=scores, title="Score Distribution (Box Plot)")
                    st.plotly_chart(fig, use_container_width=True)
    
    def show_settings_page(self):
        """Display settings page."""
        st.header("Settings")
        
        st.subheader("API Configuration")
        api_url = st.text_input("API Base URL", value=self.api_url)
        
        if st.button("Update API URL"):
            self.api_url = api_url
            st.success("API URL updated!")
        
        st.subheader("System Information")
        st.write(f"**Current API URL:** {self.api_url}")
        st.write(f"**Dashboard Version:** 1.0.0")
        st.write(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def get_exams(self):
        """Get list of exams."""
        return self.make_api_request('/exams') or []
    
    def get_total_exams(self):
        """Get total number of exams."""
        exams = self.get_exams()
        return len(exams)
    
    def get_processed_sheets(self):
        """Get number of processed sheets."""
        sheets_data = self.make_api_request('/omr-sheets?status=completed')
        if sheets_data and 'omr_sheets' in sheets_data:
            return len(sheets_data['omr_sheets'])
        return 0
    
    def get_average_score(self):
        """Get average score across all sheets."""
        sheets_data = self.make_api_request('/omr-sheets')
        if sheets_data and 'omr_sheets' in sheets_data:
            sheets = sheets_data['omr_sheets']
            scores = [s['total_score'] for s in sheets if s['total_score'] is not None]
            return sum(scores) / len(scores) if scores else 0
        return 0
    
    def get_recent_sheets(self):
        """Get recent OMR sheets."""
        sheets_data = self.make_api_request('/omr-sheets?per_page=5')
        if sheets_data and 'omr_sheets' in sheets_data:
            return sheets_data['omr_sheets']
        return []

def main():
    """Main function to run the dashboard."""
    dashboard = OMRDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
