import os
import uuid
import logging
from flask import render_template, request, redirect, url_for, flash, jsonify, session
from werkzeug.utils import secure_filename
from app import app
from viton_model.cp_vton import process_images
from viton_model.preprocessing import preprocess_person_image, preprocess_clothing_image

# Helper function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Helper function to generate unique filenames
def get_unique_filename(filename):
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    return new_filename

@app.route('/')
def index():
    # Sample clothing items available in the application
    sample_clothes = [
        {"id": "tshirt", "name": "T-Shirt", "image": "static/img/sample_clothes/tshirt.svg"},
        {"id": "jacket", "name": "Jacket", "image": "static/img/sample_clothes/jacket.svg"},
        {"id": "dress", "name": "Dress", "image": "static/img/sample_clothes/dress.svg"}
    ]
    return render_template('index.html', sample_clothes=sample_clothes)

@app.route('/upload_person', methods=['POST'])
def upload_person():
    if 'person_image' not in request.files:
        flash('No file part', 'error')
        return redirect(request.url)
    
    file = request.files['person_image']
    
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = get_unique_filename(secure_filename(file.filename))
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'person', filename)
        file.save(filepath)
        
        # Preprocess the person image for the model
        try:
            processed_person_path = preprocess_person_image(filepath)
            session['person_image'] = processed_person_path
            return jsonify({'success': True, 'person_image': processed_person_path})
        except Exception as e:
            logging.error(f"Error processing person image: {str(e)}")
            flash('Error processing person image', 'error')
            return jsonify({'success': False, 'error': 'Error processing person image'})
    
    flash('File type not allowed', 'error')
    return jsonify({'success': False, 'error': 'File type not allowed'})

@app.route('/upload_clothing', methods=['POST'])
def upload_clothing():
    if 'clothing_image' not in request.files:
        flash('No file part', 'error')
        return redirect(request.url)
    
    file = request.files['clothing_image']
    
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = get_unique_filename(secure_filename(file.filename))
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'clothes', filename)
        file.save(filepath)
        
        # Preprocess the clothing image for the model
        try:
            processed_clothing_path = preprocess_clothing_image(filepath)
            session['clothing_image'] = processed_clothing_path
            return jsonify({'success': True, 'clothing_image': processed_clothing_path})
        except Exception as e:
            logging.error(f"Error processing clothing image: {str(e)}")
            flash('Error processing clothing image', 'error')
            return jsonify({'success': False, 'error': 'Error processing clothing image'})
    
    flash('File type not allowed', 'error')
    return jsonify({'success': False, 'error': 'File type not allowed'})

@app.route('/select_sample_clothing', methods=['POST'])
def select_sample_clothing():
    clothing_id = request.form.get('clothing_id')
    
    if not clothing_id:
        return jsonify({'success': False, 'error': 'No clothing selected'})
    
    # Map sample clothing IDs to the actual image paths
    clothing_map = {
        'tshirt': 'static/img/sample_clothes/tshirt.svg',
        'jacket': 'static/img/sample_clothes/jacket.svg',
        'dress': 'static/img/sample_clothes/dress.svg'
    }
    
    if clothing_id in clothing_map:
        session['clothing_image'] = clothing_map[clothing_id]
        return jsonify({'success': True, 'clothing_image': clothing_map[clothing_id]})
    
    return jsonify({'success': False, 'error': 'Invalid clothing selection'})

@app.route('/try_on', methods=['POST'])
def try_on():
    person_image = session.get('person_image')
    clothing_image = session.get('clothing_image')
    
    if not person_image or not clothing_image:
        flash('Please upload both person and clothing images', 'error')
        return redirect(url_for('index'))
    
    try:
        # Process the images with the CP-VTON model
        result_image_path = process_images(person_image, clothing_image)
        session['result_image'] = result_image_path
        return redirect(url_for('result'))
    except Exception as e:
        logging.error(f"Error during virtual try-on: {str(e)}")
        flash('Error during virtual try-on process', 'error')
        return redirect(url_for('index'))

@app.route('/result')
def result():
    result_image = session.get('result_image')
    person_image = session.get('person_image')
    clothing_image = session.get('clothing_image')
    
    if not result_image:
        flash('No try-on result available', 'error')
        return redirect(url_for('index'))
    
    return render_template('result.html', 
                           result_image=result_image,
                           person_image=person_image,
                           clothing_image=clothing_image)

@app.route('/try_again')
def try_again():
    # Clear the session data related to the try-on process
    session.pop('result_image', None)
    session.pop('person_image', None)
    session.pop('clothing_image', None)
    return redirect(url_for('index'))
