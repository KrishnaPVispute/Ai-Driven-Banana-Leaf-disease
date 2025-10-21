
from flask import Flask, render_template, request, jsonify
import tensorflow as tf
from PIL import Image
import numpy as np
import io
from Src.logger import logging


app = Flask(__name__)


MODEL_PATH =r'model_output\leaf_disease_model.h5'

model = None
try:

    model = tf.keras.models.load_model(MODEL_PATH,compile=False)
    print(f"Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    logging.info("Issue! Check the model path")
    print(f" Error loading model: {e}")
    print(" Please Check Model path is correct")

# Define the class names in the exact same order as they were during training
CLASS_NAMES = ['Black Sigatoka', 'Healthy', 'Not a Leaf', 'Potassium Deficiency', 'Yellow Sigatoka']

def preprocess_image(image_bytes):
    """
    Preprocesses
    - Resizes image to 224x224 pixels.
    - Converts image to a NumPy array.
    - Normalizes pixel values to be between 0 and 1.
    - Expands dimensions to create a batch of 1.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    img = img.resize((224, 224))
    img_array = np.array(img)
    img_array = img_array / 255.0  # Normalize
    img_array = np.expand_dims(img_array, axis=0) # Add batch dimension
    return img_array

# --- Routes ---
@app.route('/')
def home():
    """Renders the main HTML page for the application."""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """
    Take input fro user via a POST request, preprocesses it,
    uses the loaded model to make a prediction, and returns the
    result as JSON.
    """
    if model is None:
        return jsonify({'error': 'Model is not loaded'}), 500

    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request'}), 400
    
    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No image selected for uploading'}), 400

    if file:
        try:
            # Read image bytes from the uploaded file
            image_bytes = file.read()
            # Preprocess the image
            processed_image = preprocess_image(image_bytes)
            # Make a prediction using the model
            prediction = model.predict(processed_image)
            
            # Process the prediction result
            scores = prediction[0]
            predicted_index = np.argmax(scores)
            predicted_class = CLASS_NAMES[predicted_index]
            confidence = float(np.max(scores))

            # Apply out-of-distribution logic
            if predicted_class == 'Not a Leaf' or confidence < 0.5:
                result_text = "This does not appear to be a leaf."
                logging.info("No leaf found in image")
            else:
                result_text = f"Predicted Disease: {predicted_class} (Confidence: {round(confidence * 100)}%)"
                logging.info(f"Model Has Predicted the Disease : {predicted_class} with the Confidence of :{round(confidence * 100)}%")

            return jsonify({'prediction': result_text})

        except Exception as e:
            print(f"An error occurred during prediction: {e}")
            return jsonify({'error': 'Error processing the image.'}), 500

    return jsonify({'error': 'An unknown error occurred'}), 500

# The main entry point for the application
if __name__ == '__main__':
    """
    Runs the Flask app. 
    'host="0.0.0.0"' makes the app accessible on your local network.
    """
    app.run(debug=True)
