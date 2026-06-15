def classify_issue(ai_response):

    response = ai_response.lower()

    if "leak" in response:
        return "Leak"

    elif "block" in response:
        return "Blockage"

    elif "crack" in response or "broken" in response:
        return "Broken Pipe"

    else:
        return "Unknown"
    result = classify_issue("Water leakage detected")
print("result")
import pandas as pd
from datetime import datetime

data = {
    "Image Name": ["pipe1.jpg"],
    "Issue": ["Leak"],
    "Date": [datetime.now()]
}

df = pd.DataFrame(data)

df.to_excel("issues.xlsx", index=False)

print("Saved")