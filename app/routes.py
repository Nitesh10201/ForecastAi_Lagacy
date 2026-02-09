from flask import Blueprint, render_template, request, jsonify, current_app
import os, uuid, json, re
from werkzeug.utils import secure_filename
import pandas as pd
from .forecasting import preprocess_data, generate_forecast
from flask import session, redirect, url_for

from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

main = Blueprint('main', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'csv', 'xlsx', 'xls'}


@main.route('/')
def home():
    if current_user.is_authenticated:
        return render_template('index.html')  # This page shows after login
    else:
        return redirect(url_for('auth.login'))  # Redirect if not logged in




@main.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())
        unique_filename = f"{unique_id}_{filename}"
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)

        try:
            if file_path.lower().endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            else:
                df = pd.read_csv(file_path)

            df = preprocess_data(df)
            forecast_result = generate_forecast(df)

            forecast_path = os.path.join(current_app.config['FORECAST_FOLDER'], f"{unique_id}_forecast.json")
            with open(forecast_path, 'w') as f:
                json.dump(forecast_result, f, default=str)

            return jsonify({
                'success': True,
                'forecast_id': unique_id,
                'filename': file.filename,
                'forecast': forecast_result
            })

        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'error': str(e)}), 400

    return jsonify({'error': 'File type not allowed'}), 400

@main.route('/forecast/<forecast_id>')
def forecast_page(forecast_id):
    if not re.match(r'^[a-f0-9\-]+$', forecast_id):
        return jsonify({'error': 'Invalid forecast ID'}), 400

    forecast_files = [f for f in os.listdir(current_app.config['FORECAST_FOLDER']) if f.startswith(f"{forecast_id}_")]
    if not forecast_files:
        return jsonify({'error': 'Forecast not found'}), 404

    forecast_path = os.path.join(current_app.config['FORECAST_FOLDER'], forecast_files[0])
    with open(forecast_path, 'r') as f:
        forecast_data = json.load(f)

    return render_template('forecast.html', forecast=forecast_data, forecast_id=forecast_id)

@main.route('/about')
def about():
    return render_template('about.html')

@main.route('/faq')
def faq():
    return render_template('faq.html')
