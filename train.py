import os
import pickle
import kagglehub
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Download dataset
dataset_dir = kagglehub.dataset_download("rmeghaganesh/karnataka-crop-dataset-for-ml-models")
csv_path = os.path.join(dataset_dir, "karnataka_crop_dataset_V2.csv")

df = pd.read_csv(csv_path)
df = df.drop(columns=['district'])

X = df.drop(columns=['label'])

le_soil = LabelEncoder()
le_season = LabelEncoder()
le_region = LabelEncoder()
X['soil_type'] = le_soil.fit_transform(X['soil_type'])
X['season'] = le_season.fit_transform(X['season'])
X['region'] = le_region.fit_transform(X['region'])

le_label = LabelEncoder()
Y = le_label.fit_transform(df['label'])

scaler = StandardScaler()
num_cols = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
X[num_cols] = scaler.fit_transform(X[num_cols])

X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.3, random_state=42)


model = RandomForestClassifier()
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(f"Random Forest Accuracy: {accuracy_score(y_test, y_pred)}")
print(f"Precision: {precision_score(y_test, y_pred, average='weighted')}")
print(f"Recall:    {recall_score(y_test, y_pred, average='weighted')}")
print(f"F1 Score:  {f1_score(y_test, y_pred, average='weighted')}")
print(f"Random Forest Confusion Matrix: \n{confusion_matrix(y_test, y_pred)}")
print(f"Random Forest Classification Report: \n{classification_report(y_test, y_pred)}")

os.makedirs("Models", exist_ok=True)
with open("Models/randomforest-model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Done! Both models saved to Models/")


