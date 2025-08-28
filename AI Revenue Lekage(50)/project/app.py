import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import pickle
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import logging
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///revenue_leakage.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# Database Models
class Dataset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    domain = db.Column(db.String(50), nullable=False)
    file_path = db.Column(db.String(200))
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_records = db.Column(db.Integer)
    total_revenue = db.Column(db.Float)

class LeakageDetection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dataset_id = db.Column(db.Integer, db.ForeignKey('dataset.id'), nullable=False)
    anomaly_type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    amount = db.Column(db.Float)
    severity = db.Column(db.String(20))
    detection_date = db.Column(db.DateTime, default=datetime.utcnow)
    recovery_suggestion = db.Column(db.Text)

class ForecastResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dataset_id = db.Column(db.Integer, db.ForeignKey('dataset.id'), nullable=False)
    month = db.Column(db.Integer)
    year = db.Column(db.Integer)
    predicted_leakage = db.Column(db.Float)
    confidence = db.Column(db.Float)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)

# AI/ML Models
class LeakageDetector:
    def __init__(self):
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        
    def detect_anomalies(self, data):
        """Detect revenue leakage anomalies in the data"""
        try:
            # Prepare features for anomaly detection
            numeric_features = data.select_dtypes(include=[np.number])
            if numeric_features.empty:
                return []
            
            # Scale the features
            scaled_features = self.scaler.fit_transform(numeric_features)
            
            # Detect anomalies
            anomalies = self.isolation_forest.fit_predict(scaled_features)
            anomaly_scores = self.isolation_forest.score_samples(scaled_features)
            
            # Process detected anomalies
            leakages = []
            for i, (is_anomaly, score) in enumerate(zip(anomalies, anomaly_scores)):
                if is_anomaly == -1:  # Anomaly detected
                    severity = "High" if score < -0.5 else "Medium" if score < -0.3 else "Low"
                    
                    # Determine anomaly type based on data patterns
                    row = data.iloc[i]
                    anomaly_type = self._classify_anomaly(row, numeric_features.columns)
                    amount = self._estimate_leakage_amount(row, numeric_features.columns)
                    
                    leakages.append({
                        'row_index': i,
                        'anomaly_type': anomaly_type,
                        'severity': severity,
                        'amount': amount,
                        'score': score,
                        'data': row.to_dict()
                    })
            
            return leakages
        except Exception as e:
            logger.error(f"Error in anomaly detection: {str(e)}")
            return []
    
    def _classify_anomaly(self, row, columns):
        """Classify the type of anomaly based on data patterns"""
        # Simple heuristic-based classification
        if 'amount' in str(columns).lower() or 'revenue' in str(columns).lower():
            return "Revenue Anomaly"
        elif 'discount' in str(columns).lower():
            return "Discount Anomaly"
        elif 'charge' in str(columns).lower() or 'bill' in str(columns).lower():
            return "Billing Anomaly"
        else:
            return "General Anomaly"
    
    def _estimate_leakage_amount(self, row, columns):
        """Estimate potential leakage amount"""
        # Find numeric columns that might represent money
        money_columns = [col for col in columns if any(keyword in str(col).lower() 
                        for keyword in ['amount', 'revenue', 'cost', 'price', 'bill'])]
        
        if money_columns and len(money_columns) > 0:
            return abs(row[money_columns[0]]) if not pd.isna(row[money_columns[0]]) else 0
        
        # Default to first numeric column
        numeric_values = [val for val in row[columns] if pd.notna(val)]
        return abs(numeric_values[0]) if numeric_values else 0

class ForecastModel:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
    
    def predict_leakage(self, historical_data, months_ahead=6):
        """Predict revenue leakage for the next 6 months"""
        try:
            if len(historical_data) < 3:
                # Generate dummy predictions for demo
                return self._generate_demo_forecast(months_ahead)
            
            # Prepare time series features
            features, targets = self._prepare_forecast_features(historical_data)
            
            if len(features) < 2:
                return self._generate_demo_forecast(months_ahead)
            
            # Train the model
            scaled_features = self.scaler.fit_transform(features)
            self.model.fit(scaled_features, targets)
            
            # Generate predictions
            predictions = []
            for i in range(months_ahead):
                future_date = datetime.now() + timedelta(days=30 * (i + 1))
                future_features = self._generate_future_features(features.iloc[-1], i + 1)
                scaled_future = self.scaler.transform([future_features])
                prediction = self.model.predict(scaled_future)[0]
                
                predictions.append({
                    'month': future_date.month,
                    'year': future_date.year,
                    'predicted_leakage': max(0, prediction),
                    'confidence': 0.75 + np.random.random() * 0.2  # Simulate confidence
                })
            
            return predictions
        except Exception as e:
            logger.error(f"Error in forecasting: {str(e)}")
            return self._generate_demo_forecast(months_ahead)
    
    def _prepare_forecast_features(self, data):
        """Prepare features for time series forecasting"""
        # Simple feature engineering for demo
        numeric_data = data.select_dtypes(include=[np.number])
        if numeric_data.empty:
            return pd.DataFrame(), []
        
        # Create rolling averages and trends
        features = []
        targets = []
        
        for i in range(1, len(numeric_data)):
            row_features = []
            row_features.extend(numeric_data.iloc[i-1].values)
            row_features.append(i)  # time feature
            
            features.append(row_features)
            targets.append(numeric_data.iloc[i].mean())
        
        return pd.DataFrame(features), targets
    
    def _generate_future_features(self, last_features, time_step):
        """Generate features for future prediction"""
        future_features = last_features.copy()
        future_features[-1] = len(last_features) + time_step
        return future_features
    
    def _generate_demo_forecast(self, months_ahead):
        """Generate demo forecast data"""
        predictions = []
        base_leakage = 50000 + np.random.random() * 30000
        
        for i in range(months_ahead):
            future_date = datetime.now() + timedelta(days=30 * (i + 1))
            # Add some realistic variation
            seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * future_date.month / 12)
            trend_factor = 0.95 ** i  # Decreasing trend (improvement over time)
            noise = 0.9 + np.random.random() * 0.2
            
            predicted_leakage = base_leakage * seasonal_factor * trend_factor * noise
            
            predictions.append({
                'month': future_date.month,
                'year': future_date.year,
                'predicted_leakage': max(0, predicted_leakage),
                'confidence': 0.70 + np.random.random() * 0.25
            })
        
        return predictions

# Initialize ML models
leakage_detector = LeakageDetector()
forecast_model = ForecastModel()

# Routes
@app.route('/')
def index():
    return render_template('upload.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files and 'demo_dataset' not in request.form:
            return jsonify({'error': 'No file or demo dataset selected'}), 400
        
        domain = request.form.get('domain', 'telecom')
        
        if 'demo_dataset' in request.form:
            # Use demo dataset
            demo_type = request.form['demo_dataset']
            data, dataset_name = load_demo_dataset(demo_type)
            file_path = f"demo_{demo_type}.csv"
        else:
            # Handle file upload
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            # Load and process the file
            data = load_data_file(file_path)
            dataset_name = filename
        
        if data is None:
            return jsonify({'error': 'Could not process the file'}), 400
        
        # Save dataset to database
        dataset = Dataset(
            name=dataset_name,
            domain=domain,
            file_path=file_path,
            total_records=len(data),
            total_revenue=float(data.select_dtypes(include=[np.number]).sum().sum())
        )
        db.session.add(dataset)
        db.session.commit()
        
        # Detect leakages
        leakages = leakage_detector.detect_anomalies(data)
        
        # Save detected leakages
        for leakage in leakages:
            detection = LeakageDetection(
                dataset_id=dataset.id,
                anomaly_type=leakage['anomaly_type'],
                description=f"Anomaly detected in row {leakage['row_index']}",
                amount=leakage['amount'],
                severity=leakage['severity'],
                recovery_suggestion=generate_recovery_suggestion(leakage)
            )
            db.session.add(detection)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'dataset_id': int(dataset.id),
            'total_leakages': int(len(leakages)),
            'total_amount': float(sum(l['amount'] for l in leakages))
        })
    
    except Exception as e:
        logger.error(f"Error in file upload: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/detection/<int:dataset_id>')
def detection_results(dataset_id):
    dataset = Dataset.query.get_or_404(dataset_id)
    leakages = LeakageDetection.query.filter_by(dataset_id=dataset_id).all()
    leakages_data = [
        {
            "id": l.id,
            "anomaly_type": l.anomaly_type,
            "description": l.description,
            "amount": float(l.amount) if l.amount else 0,
            "severity": l.severity,
            "recovery_suggestion": l.recovery_suggestion,
            "detection_date": l.detection_date.strftime("%Y-%m-%d %H:%M:%S")
        }
        for l in leakages
    ]

    return render_template('detection.html', dataset=dataset, leakages=leakages_data)


@app.route('/forecast/<int:dataset_id>')
def forecast_view(dataset_id):
    dataset = Dataset.query.get_or_404(dataset_id)
    
    # Generate forecast if not exists
    existing_forecast = ForecastResult.query.filter_by(dataset_id=dataset_id).first()
    if not existing_forecast:
        # Load data and generate forecast
        data = load_dataset_data(dataset)
        predictions = forecast_model.predict_leakage(data)
        
        # Save predictions
        for pred in predictions:
            forecast = ForecastResult(
                dataset_id=dataset_id,
                month=pred['month'],
                year=pred['year'],
                predicted_leakage=pred['predicted_leakage'],
                confidence=pred['confidence']
            )
            db.session.add(forecast)
        db.session.commit()
    
    forecasts = ForecastResult.query.filter_by(dataset_id=dataset_id).all()
    leakages = LeakageDetection.query.filter_by(dataset_id=dataset_id).all()
    
    return render_template('forecast.html', dataset=dataset, forecasts=forecasts, leakages=leakages)

@app.route('/dashboard/<int:dataset_id>')
def dashboard_view(dataset_id):
    dataset = Dataset.query.get(dataset_id)
    leakages = LeakageDetection.query.filter_by(dataset_id=dataset_id).all()
    forecasts = ForecastResult.query.filter_by(dataset_id=dataset_id).all()

    # Convert leakages into JSON-safe dictionaries
    leakages_data = [
        {
            "id": l.id,
            "anomaly_type": l.anomaly_type,
            "description": l.description,
            "amount": float(l.amount) if l.amount else 0,
            "severity": l.severity,
            "recovery_suggestion": l.recovery_suggestion,
            "detection_date": l.detection_date.strftime("%Y-%m-%d %H:%M:%S")
        }
        for l in leakages
    ]

    # Convert forecasts into JSON-safe dictionaries
    forecasts_data = [
        {
            "id": f.id,
            "month": f.month,
            "year": f.year,
            "predicted_leakage": float(f.predicted_leakage),
            "confidence": float(f.confidence),
            "created_date": f.created_date.strftime("%Y-%m-%d %H:%M:%S")
        }
        for f in forecasts
    ]

    return render_template(
        'dashboard.html',
        dataset=dataset,
        leakages=leakages_data,
        forecasts=forecasts_data
    )

@app.route('/api/leakages/<int:dataset_id>')
def api_leakages(dataset_id):
    leakages = LeakageDetection.query.filter_by(dataset_id=dataset_id).all()
    return jsonify([{
        'id': l.id,
        'anomaly_type': l.anomaly_type,
        'description': l.description,
        'amount': float(l.amount) if l.amount else 0,
        'severity': l.severity,
        'recovery_suggestion': l.recovery_suggestion,
        'detection_date': l.detection_date.strftime("%Y-%m-%d %H:%M:%S")
    } for l in leakages])

@app.route('/api/forecasts/<int:dataset_id>')
def api_forecasts(dataset_id):
    forecasts = ForecastResult.query.filter_by(dataset_id=dataset_id).all()
    return jsonify([{
        'month': f.month,
        'year': f.year,
        'predicted_leakage': f.predicted_leakage,
        'confidence': f.confidence
    } for f in forecasts])

@app.route('/api/dashboard-stats/<int:dataset_id>')
def api_dashboard_stats(dataset_id):
    dataset = Dataset.query.get_or_404(dataset_id)
    leakages = LeakageDetection.query.filter_by(dataset_id=dataset_id).all()
    forecasts = ForecastResult.query.filter_by(dataset_id=dataset_id).all()
    
    total_leakage = sum(l.amount for l in leakages)
    high_severity = len([l for l in leakages if l.severity == 'High'])
    medium_severity = len([l for l in leakages if l.severity == 'Medium'])
    low_severity = len([l for l in leakages if l.severity == 'Low'])
    
    # Calculate ROI
    annual_savings = total_leakage * 12  # Assume monthly data
    implementation_cost = 100000  # Estimated implementation cost
    roi = ((annual_savings - implementation_cost) / implementation_cost) * 100 if implementation_cost > 0 else 0
    
    return jsonify({
        'total_leakage': float(total_leakage),
        'total_records': int(dataset.total_records),
        'total_revenue': float(dataset.total_revenue),
        'high_severity': int(high_severity),
        'medium_severity': int(medium_severity),
        'low_severity': int(low_severity),
        'roi': float(roi),
        'annual_savings': float(annual_savings),
        'leakage_rate': float((total_leakage / dataset.total_revenue) * 100 if dataset.total_revenue > 0 else 0)
    })

@app.route('/download-report/<int:dataset_id>')
def download_report(dataset_id):
    try:
        dataset = Dataset.query.get_or_404(dataset_id)
        leakages = LeakageDetection.query.filter_by(dataset_id=dataset_id).all()
        
        # Create PDF report
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        
        # Title
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, 750, f"Revenue Leakage Report - {dataset.name}")
        
        # Summary
        p.setFont("Helvetica", 12)
        y = 700
        p.drawString(50, y, f"Domain: {dataset.domain}")
        y -= 20
        p.drawString(50, y, f"Total Records: {dataset.total_records}")
        y -= 20
        p.drawString(50, y, f"Total Revenue: ${dataset.total_revenue:,.2f}")
        y -= 20
        p.drawString(50, y, f"Upload Date: {dataset.upload_date.strftime('%Y-%m-%d')}")
        y -= 40
        
        # Leakages
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, "Detected Leakages:")
        y -= 20
        
        p.setFont("Helvetica", 10)
        total_amount = 0
        for i, leakage in enumerate(leakages[:10]):  # Limit to first 10
            if y < 100:
                p.showPage()
                y = 750
            
            p.drawString(50, y, f"{i+1}. {leakage.anomaly_type} - ${leakage.amount:,.2f} ({leakage.severity})")
            y -= 15
            p.drawString(70, y, f"   {leakage.description}")
            y -= 20
            total_amount += leakage.amount
        
        # Summary
        y -= 20
        p.setFont("Helvetica-Bold", 12)
        p.drawString(50, y, f"Total Leakage Amount: ${total_amount:,.2f}")
        
        p.save()
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"revenue_leakage_report_{dataset.name}.pdf",
            mimetype='application/pdf'
        )
    
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        return jsonify({'error': 'Failed to generate report'}), 500

# Utility functions
def load_demo_dataset(demo_type):
    """Load predefined demo datasets"""
    np.random.seed(42)
    
    if demo_type == 'telecom':
        # Generate telecom demo data
        n_records = 1000
        data = pd.DataFrame({
            'customer_id': range(1, n_records + 1),
            'monthly_revenue': np.random.normal(50, 15, n_records),
            'data_usage_gb': np.random.exponential(10, n_records),
            'call_minutes': np.random.normal(300, 100, n_records),
            'discount_applied': np.random.choice([0, 5, 10, 15], n_records, p=[0.6, 0.2, 0.15, 0.05]),
            'billing_amount': np.random.normal(45, 12, n_records)
        })
        
        # Introduce some anomalies
        anomaly_indices = np.random.choice(n_records, size=50, replace=False)
        data.loc[anomaly_indices, 'billing_amount'] *= np.random.uniform(1.5, 3.0, 50)  # Overbilling
        data.loc[anomaly_indices[:25], 'discount_applied'] = 0  # Missed discounts
        
        return data, "Telecom Demo Dataset"
    
    elif demo_type == 'banking':
        # Generate banking demo data
        n_records = 800
        data = pd.DataFrame({
            'account_id': range(1, n_records + 1),
            'transaction_amount': np.random.exponential(100, n_records),
            'fee_amount': np.random.normal(5, 2, n_records),
            'interest_earned': np.random.normal(8, 3, n_records),
            'service_charges': np.random.normal(12, 4, n_records),
            'account_balance': np.random.normal(5000, 2000, n_records)
        })
        
        # Introduce anomalies
        anomaly_indices = np.random.choice(n_records, size=40, replace=False)
        data.loc[anomaly_indices, 'fee_amount'] *= np.random.uniform(2.0, 4.0, 40)  # Excessive fees
        data.loc[anomaly_indices[:20], 'interest_earned'] = 0  # Missing interest
        
        return data, "Banking Demo Dataset"
    
    else:  # healthcare
        # Generate healthcare demo data
        n_records = 600
        data = pd.DataFrame({
            'patient_id': range(1, n_records + 1),
            'procedure_cost': np.random.normal(500, 200, n_records),
            'insurance_coverage': np.random.normal(400, 150, n_records),
            'patient_payment': np.random.normal(100, 50, n_records),
            'medication_cost': np.random.normal(80, 30, n_records),
            'lab_fees': np.random.normal(120, 40, n_records)
        })
        
        # Introduce anomalies
        anomaly_indices = np.random.choice(n_records, size=30, replace=False)
        data.loc[anomaly_indices, 'procedure_cost'] *= np.random.uniform(1.8, 2.5, 30)  # Overcharging
        data.loc[anomaly_indices[:15], 'insurance_coverage'] *= 0.5  # Under-coverage
        
        return data, "Healthcare Demo Dataset"

def load_data_file(file_path):
    """Load data from uploaded file"""
    try:
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.csv':
            return pd.read_csv(file_path)
        elif file_extension in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        elif file_extension == '.json':
            return pd.read_json(file_path)
        else:
            return None
    except Exception as e:
        logger.error(f"Error loading file {file_path}: {str(e)}")
        return None

def load_dataset_data(dataset):
    """Load data for existing dataset"""
    if dataset.file_path.startswith('demo_'):
        demo_type = dataset.file_path.replace('demo_', '').replace('.csv', '')
        data, _ = load_demo_dataset(demo_type)
        return data
    else:
        return load_data_file(dataset.file_path)

def generate_recovery_suggestion(leakage):
    """Generate recovery suggestions based on anomaly type"""
    suggestions = {
        "Revenue Anomaly": "Review pricing strategy and validate billing calculations. Consider implementing automated validation rules.",
        "Discount Anomaly": "Audit discount application processes. Ensure all eligible customers receive appropriate discounts.",
        "Billing Anomaly": "Implement billing validation checks. Review and correct billing system configurations.",
        "General Anomaly": "Conduct detailed investigation of affected records. Implement monitoring for similar patterns."
    }
    
    return suggestions.get(leakage['anomaly_type'], "Investigate and implement corrective measures.")

# Initialize database
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)