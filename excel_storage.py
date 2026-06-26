import pandas as pd
from datetime import datetime
import os

class ExcelStorage:
    def __init__(self, filename="detection_results.xlsx"):
        self.filename = filename
        if not os.path.exists(filename):
            df = pd.DataFrame(columns=["Image Name", "Detected Issue", "Category", "Confidence", "Date", "Time"])
            df.to_excel(filename, index=False)
    
    def save_result(self, image_name, description, category, confidence):
        df = pd.read_excel(self.filename)
        now = datetime.now()
        new_row = pd.DataFrame([{
            "Image Name": image_name,
            "Detected Issue": description,
            "Category": category,
            "Confidence": confidence,
            "Date": now.strftime("%Y-%m-%d"),
            "Time": now.strftime("%H:%M:%S")
        }])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_excel(self.filename, index=False)
        print(f"Saved: {image_name} → {category}")
    
    def get_statistics(self):
        df = pd.read_excel(self.filename)
        return {
            "total": len(df),
            "by_category": df["Category"].value_counts().to_dict()
        }