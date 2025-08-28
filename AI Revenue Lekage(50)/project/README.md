# AI Revenue Leakage Prevention & Recovery System

A comprehensive, production-ready solution for detecting, analyzing, and preventing revenue leakages across multiple industries using advanced AI and machine learning techniques.

## 🎯 Overview

This system provides end-to-end revenue leakage management capabilities including:
- **Intelligent Detection**: AI-powered anomaly detection to identify revenue leakages
- **Predictive Analytics**: 6-month forecasting to prevent future losses
- **Cross-Domain Support**: Specialized modules for Telecom, Banking, and Healthcare
- **Executive Dashboard**: Comprehensive visualization and reporting tools
- **Automated Recovery**: AI-generated recovery suggestions and action plans

## 🚀 Features

### Core Capabilities
- **Data Ingestion**: Support for PDF, Excel, CSV, and JSON file uploads
- **ML-Powered Detection**: Isolation Forest and Random Forest models for anomaly detection
- **LLM Integration**: OpenAI/Gemini API for plain-English explanations
- **Predictive Modeling**: 6-month revenue leakage forecasting
- **ROI Calculator**: Quantify potential savings and return on investment
- **Interactive Dashboards**: Real-time visualizations with Chart.js and D3.js

### Multi-Page Application
1. **Upload Page**: Data ingestion with demo datasets
2. **Detection Results**: Sortable, searchable leakage analysis
3. **Forecast Analysis**: Predictive insights and ROI calculations
4. **Executive Dashboard**: Comprehensive overview with heatmaps and metrics

### Industry-Specific Modules
- **Telecom**: Billing anomalies, missed discounts, roaming charge errors
- **Banking**: Fee discrepancies, interest calculation errors, overdraft issues
- **Healthcare**: Procedure overcharging, insurance billing errors, medication charges

## 🏗️ Architecture

### Backend (Flask)
- **Framework**: Flask with SQLAlchemy ORM
- **Database**: SQLite (easily configurable to MySQL/PostgreSQL)
- **ML Libraries**: scikit-learn, pandas, numpy
- **PDF Generation**: ReportLab for automated reporting

### Frontend
- **UI Framework**: Responsive HTML5/CSS3 with Tailwind CSS
- **JavaScript**: Vanilla JS with Chart.js and D3.js for visualizations
- **Design**: Modern, Apple-level aesthetics with micro-interactions

### AI/ML Stack
- **Anomaly Detection**: Isolation Forest for unsupervised learning
- **Forecasting**: Random Forest Regression for time series prediction
- **Data Processing**: Pandas for ETL operations
- **Feature Engineering**: Automated feature scaling and selection

## 📦 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager
- 4GB RAM minimum (8GB recommended)

### Step-by-Step Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd ai-revenue-leakage-system
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize Database**
   ```bash
   python -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

5. **Generate Sample Data** (Optional)
   ```bash
   python sample_data/generate_samples.py
   ```

6. **Start the Application**
   ```bash
   python app.py
   ```

7. **Access the Application**
   - Open your browser and navigate to `http://localhost:5000`
   - The application will be running with the upload page ready

### Production Deployment

For production deployment, consider:

1. **Environment Variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-production-secret-key
   export DATABASE_URL=your-production-database-url
   ```

2. **Database Configuration**
   - Update `app.config['SQLALCHEMY_DATABASE_URI']` for production database
   - Run migrations: `flask db upgrade`

3. **Web Server**
   ```bash
   # Using Gunicorn
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

## 📊 Usage Guide

### Quick Start with Demo Data

1. **Upload Demo Dataset**
   - Navigate to the home page
   - Select a domain (Telecom, Banking, or Healthcare)
   - Click on one of the demo dataset buttons
   - Click "Start Analysis"

2. **Review Detection Results**
   - View detected leakages in the sortable table
   - Filter by severity or anomaly type
   - Search specific descriptions
   - Export results as needed

3. **Analyze Forecasts**
   - Navigate to the Forecast page
   - Review 6-month predictions
   - Use the ROI Calculator to estimate savings
   - Adjust parameters for different scenarios

4. **Executive Dashboard**
   - Access comprehensive overview
   - Interact with heatmaps and charts
   - Generate AI-powered insights
   - Export executive reports

### Custom Data Upload

1. **Prepare Your Data**
   - Ensure data includes numerical columns for analysis
   - Supported formats: CSV, Excel (.xlsx, .xls), JSON
   - Maximum file size: 16MB

2. **Upload Process**
   - Select appropriate domain
   - Choose file upload option
   - Wait for processing (typically 30-60 seconds)
   - Review results in the detection interface

## 🔧 Configuration Options

### Machine Learning Parameters
```python
# In app.py - LeakageDetector class
contamination=0.1          # Expected proportion of anomalies
random_state=42           # For reproducible results
n_estimators=100         # Number of trees in Random Forest
```

### UI Customization
```css
/* In static/css/dashboard.css */
:root {
  --primary-color: #2563eb;
  --secondary-color: #10b981;
  --accent-color: #f59e0b;
}
```

### Database Schema
The system automatically creates the following tables:
- `dataset`: Stores uploaded dataset metadata
- `leakage_detection`: Stores detected anomalies
- `forecast_result`: Stores prediction results

## 🧪 Testing

### Manual Testing
1. Test with provided demo datasets
2. Verify all navigation flows
3. Check export functionality
4. Test responsive design on different screen sizes

### Data Quality Validation
```python
# Example validation for custom data
def validate_data(df):
    required_columns = ['amount', 'customer_id']
    return all(col in df.columns for col in required_columns)
```

## 📈 Performance Optimization

### Recommended Optimizations
1. **Database Indexing**: Add indexes on frequently queried columns
2. **Caching**: Implement Redis for forecast caching
3. **Async Processing**: Use Celery for large file processing
4. **CDN**: Serve static assets via CDN for better performance

### Monitoring
- Monitor memory usage during large file uploads
- Track ML model performance metrics
- Set up logging for error tracking

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Make changes and test thoroughly
4. Submit pull request with detailed description

### Code Standards
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings to all functions
- Maintain test coverage above 80%

## 📚 API Documentation

### Key Endpoints
- `POST /upload`: Upload and process data files
- `GET /api/leakages/<dataset_id>`: Retrieve leakage data
- `GET /api/forecasts/<dataset_id>`: Get forecast results
- `GET /api/dashboard-stats/<dataset_id>`: Dashboard statistics

### Response Formats
All API responses follow standard JSON format:
```json
{
  "success": true,
  "data": {...},
  "message": "Operation completed successfully"
}
```

## 🚨 Troubleshooting

### Common Issues

**Upload Failures**
- Check file format and size limits
- Ensure data contains numerical columns
- Verify sufficient disk space

**Model Training Errors**
- Confirm minimum data requirements (50+ records)
- Check for data quality issues
- Review memory usage during processing

**Dashboard Loading Issues**
- Clear browser cache
- Check network connectivity
- Verify API endpoints are responding

### Support Resources
- Check logs in the console for detailed error messages
- Review sample data formats in `sample_data/` directory
- Test with demo datasets first to verify system functionality

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🎉 Acknowledgments

Built with modern web technologies and best practices for production deployment. Designed for hackathons, demos, and real-world enterprise usage.

---

**Ready for Production Deployment** ✅

This system is designed with enterprise-grade architecture and can be deployed immediately for production use with proper database and infrastructure setup.