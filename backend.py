from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from datetime import datetime
import json

# --- Flask App Configuration ---
app = Flask(__name__)
# Enable Cross-Origin Resource Sharing (CORS) for the frontend,
# allowing the frontend to make requests to this backend.
CORS(app)

# --- Disease-Specific Data and Precautions ---
# This dictionary maps a disease name to a list of recommended precautions.
DISEASE_PRECAUTIONS = {
    "Typhoid": [
        "Drink only boiled or filtered water.",
        "Wash hands with soap and water before eating and after using the toilet.",
        "Avoid eating food from unhygienic vendors.",
        "Get vaccinated if you are in a high-risk area."
    ],
    "Cholera": [
        "Use safe, clean water for drinking and cooking.",
        "Cook food thoroughly and eat it while it is hot.",
        "Sanitize and properly dispose of all human waste.",
        "Seek medical help immediately if symptoms of severe dehydration appear."
    ],
    "Dysentery": [
        "Ensure proper sanitation and hygiene in your community.",
        "Wash all fruits and vegetables thoroughly before consumption.",
        "Use latrines and ensure they are clean.",
        "Avoid contact with infected individuals and their belongings."
    ],
    "Malaria": [
        "Eliminate stagnant water sources where mosquitoes breed.",
        "Use mosquito nets, especially at night.",
        "Wear long-sleeved clothes and use insect repellent.",
        "Consult a doctor for prophylactic medication if traveling to an endemic area."
    ],
    "Dengue": [
        "Clear all standing water from containers, old tires, and pots.",
        "Use screens on windows and doors to prevent mosquito entry.",
        "Wear protective clothing and use repellent during the day.",
        "Support community-wide mosquito control programs."
    ],
    "Hepatitis A": [
        "Always wash your hands with soap and water after using the restroom and before handling food.",
        "Drink bottled or boiled water.",
        "Avoid raw or undercooked shellfish.",
        "Get the Hepatitis A vaccine."
    ],
    "Hepatitis E": [
        "Ensure all drinking water is from a safe source.",
        "Avoid consuming raw or undercooked food, particularly meat and shellfish.",
        "Practice good personal hygiene and sanitation.",
        "Be aware of local outbreaks and take extra precautions."
    ],
    "Safe": [
        "Water quality is within safe limits. Continue to monitor regularly.",
        "Promote good hygiene practices to maintain health standards."
    ]
}

# --- Machine Learning Model Setup ---
# This is a dummy multi-class dataset now including the new diseases.
data = {
    "temperature": [29, 34, 28, 32, 35, 30, 33, 27, 26, 31, 29, 30, 25, 36, 31, 29, 28, 30, 31, 33, 35, 26, 29, 30, 31],
    "ph_level": [6.5, 5.2, 7.0, 6.8, 5.0, 6.1, 7.2, 4.9, 7.5, 5.5, 6.0, 6.3, 7.8, 4.5, 5.9, 6.7, 7.0, 6.5, 5.8, 7.1, 5.3, 7.6, 6.2, 6.5, 6.0],
    "turbidity": [1.2, 3.5, 0.9, 2.1, 4.0, 2.5, 1.0, 3.8, 0.8, 3.2, 1.5, 2.0, 0.5, 4.2, 2.8, 1.1, 0.7, 1.8, 2.5, 0.9, 3.8, 0.6, 1.5, 2.1, 2.9],
    "cases_reported": [
        "Safe", "Cholera", "Safe", "Typhoid", "Cholera", "Safe", "Typhoid", "Dysentery", "Safe", "Cholera", 
        "Typhoid", "Safe", "Safe", "Dysentery", "Cholera", "Malaria", "Dengue", "Hepatitis A", "Hepatitis E",
        "Safe", "Cholera", "Hepatitis A", "Typhoid", "Dengue", "Malaria"
    ]
}

df = pd.DataFrame(data)
X = df[["temperature", "ph_level", "turbidity"]]
y = df["cases_reported"]

# Train a multi-class classifier model
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# --- Data Storage (In-memory log for this prototype) ---
# A simple list to store the history of predictions.
data_log = []

# --- API Endpoints ---
@app.route('/predict_and_log', methods=['POST'])
def predict_and_log():
    """Accepts new data, predicts the most likely disease, and logs it."""
    try:
        # Get the JSON data from the request body.
        input_data = request.json
        features = np.array([[input_data['temperature'], input_data['ph_level'], input_data['turbidity']]])
        
        # Make a multi-class prediction based on the input features.
        predicted_disease = model.predict(features)[0]
        
        # Retrieve the relevant precautions from the dictionary.
        precautions = DISEASE_PRECAUTIONS.get(predicted_disease, DISEASE_PRECAUTIONS["Safe"])
        
        # Create a new log entry with a timestamp.
        new_entry = {
            "timestamp": datetime.now().isoformat(),
            "temperature": input_data['temperature'],
            "ph_level": input_data['ph_level'],
            "turbidity": input_data['turbidity'],
            "predicted_disease": predicted_disease,
            "precautions": precautions
        }
        
        # Add the new entry to the beginning of the log.
        data_log.insert(0, new_entry) 
        
        # Keep the log from growing indefinitely by removing the oldest entry.
        if len(data_log) > 50:
            data_log.pop()
        
        return jsonify(new_entry)
        
    except Exception as e:
        # Return a 400 error if there's an issue with the request data.
        return jsonify({"error": str(e), "message": "Invalid input data. Please check the format."}), 400

@app.route('/history', methods=['GET'])
def history():
    """Returns the full history of logged predictions."""
    # Return the in-memory data log as a JSON response.
    return jsonify(data_log)

# --- Main Execution ---
# This block ensures the app only runs when the script is executed directly.
if __name__ == '__main__':
    # Start the Flask development server.
    app.run(port=5000, debug=True)
