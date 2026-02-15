from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import pickle
import os
import PyPDF2
from io import BytesIO

app = Flask(__name__)
CORS(app)  # Allow frontend to access

# Load ML model
model_path = os.path.join('model', 'risk_model.pkl')
with open(model_path, 'rb') as f:
    model = pickle.load(f)

def parse_medical_values(text):
    """Extract medical values from text"""
    import re
    values = {
        'hemoglobin': None,
        'blood_sugar': None,
        'cholesterol': None
    }
    
    # Hemoglobin patterns
    hb_patterns = [
        r'hemoglobin[:\s]+([0-9]+\.?[0-9]*)',
        r'hb[:\s]+([0-9]+\.?[0-9]*)',
        r'haemoglobin[:\s]+([0-9]+\.?[0-9]*)'
    ]
    
    # Blood sugar patterns
    bs_patterns = [
        r'blood\s+sugar[:\s]+([0-9]+\.?[0-9]*)',
        r'glucose[:\s]+([0-9]+\.?[0-9]*)',
        r'sugar[:\s]+([0-9]+\.?[0-9]*)'
    ]
    
    # Cholesterol patterns
    chol_patterns = [
        r'cholesterol[:\s]+([0-9]+\.?[0-9]*)',
        r'total\s+cholesterol[:\s]+([0-9]+\.?[0-9]*)'
    ]
    
    text_lower = text.lower()
    
    for pattern in hb_patterns:
        match = re.search(pattern, text_lower)
        if match:
            values['hemoglobin'] = float(match.group(1))
            break
    
    for pattern in bs_patterns:
        match = re.search(pattern, text_lower)
        if match:
            values['blood_sugar'] = float(match.group(1))
            break
    
    for pattern in chol_patterns:
        match = re.search(pattern, text_lower)
        if match:
            values['cholesterol'] = float(match.group(1))
            break
    
    return values

def calculate_risk_score(values, risk_level):
    """Calculate 0-100 risk score"""
    risk_base = {'Low': 15, 'Medium': 50, 'High': 85}
    score = risk_base.get(risk_level, 50)
    
    severity = 0
    count = 0
    
    if values.get('hemoglobin'):
        hb = values['hemoglobin']
        if hb < 12 or hb > 17:
            severity += 20
            count += 1
    
    if values.get('blood_sugar'):
        bs = values['blood_sugar']
        if bs < 70 or bs > 110:
            severity += 25
            count += 1
    
    if values.get('cholesterol'):
        chol = values['cholesterol']
        if chol > 200:
            severity += 20
            count += 1
    
    final_score = min(score + severity, 100)
    return int(final_score)

@app.route('/')
def home():
    return jsonify({
        'status': 'ok',
        'message': 'Medical Report Analyzer API',
        'version': '1.0'
    })

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        text = None
        
        # Check if file uploaded
        if 'file' in request.files:
            file = request.files['file']
            if file.filename.endswith('.pdf'):
                pdf_reader = PyPDF2.PdfReader(BytesIO(file.read()))
                text = ''
                for page in pdf_reader.pages:
                    text += page.extract_text()
            elif file.filename.endswith('.txt'):
                text = file.read().decode('utf-8')
        
        # Check if text provided
        elif 'text' in request.form:
            text = request.form['text']
        
        elif request.is_json:
            data = request.get_json()
            text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No input provided'}), 400
        
        # Parse values
        values = parse_medical_values(text)
        
        # Check if at least one value found
        if not any(values.values()):
            return jsonify({'error': 'Could not extract medical values'}), 400
        
        # Prepare for ML (use defaults for missing)
        ml_values = {
            'hemoglobin': values['hemoglobin'] or 14.0,
            'blood_sugar': values['blood_sugar'] or 100.0,
            'cholesterol': values['cholesterol'] or 190.0
        }
        
        # Predict
        input_data = pd.DataFrame([ml_values])
        prediction = model.predict(input_data)[0]
        
        # Calculate risk score
        risk_score = calculate_risk_score(values, prediction)
        
        # Generate simple explanation
        explanation = f"Based on your medical values, your risk level is {prediction}."
        
        return jsonify({
            'values': values,
            'risk_level': prediction,
            'risk_score': risk_score,
            'explanation': explanation
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
