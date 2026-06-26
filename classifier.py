import requests
import time
import socket


class PipeIssueClassifier:
    def __init__(self, api_key):
        self.api_key = api_key.strip()
        self.api_url = (
            "https://api-inference.huggingface.co/models/"
            "Salesforce/blip-image-captioning-base"
        )

    def test_connection(self):
        """Test if Hugging Face API is reachable"""
        try:
            socket.gethostbyname("api-inference.huggingface.co")
            return True
        except Exception:
            return False

    def analyze_image(self, image_path, retries=2):
        """Analyze image using Hugging Face API"""

        # Check internet/DNS
        if not self.test_connection():
            return {
                "description": "Cannot reach Hugging Face API. Check internet connection.",
                "confidence": 0,
                "category": "Connection Error",
            }

        try:
            with open(image_path, "rb") as f:
                image_data = f.read()
        except Exception as e:
            return {
                "description": f"Could not read image: {e}",
                "confidence": 0,
                "category": "Error",
            }

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        for attempt in range(retries):

            try:
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    data=image_data,
                    timeout=60,
                )

                print(f"Status Code: {response.status_code}")

                # Success
                if response.status_code == 200:

                    result = response.json()

                    description = ""

                    if isinstance(result, list) and len(result) > 0:
                        description = result[0].get(
                            "generated_text",
                            result[0].get("label", str(result[0]))
                        )

                    elif isinstance(result, dict):
                        description = result.get(
                            "generated_text",
                            result.get("label", str(result))
                        )

                    else:
                        description = str(result)

                    category = self.classify_issue(description)

                    return {
                        "description": description,
                        "confidence": 0.85,
                        "category": category,
                    }

                # Invalid API key
                elif response.status_code == 401:
                    return {
                        "description": "Invalid Hugging Face API key.",
                        "confidence": 0,
                        "category": "Auth Error",
                    }

                # Model loading
                elif response.status_code == 503:

                    wait_time = 5

                    try:
                        error_json = response.json()

                        if "estimated_time" in error_json:
                            wait_time = int(error_json["estimated_time"])

                    except Exception:
                        pass

                    print(f"Model loading... waiting {wait_time} sec")
                    time.sleep(wait_time)
                    continue

                else:
                    return {
                        "description": f"API Error ({response.status_code})",
                        "confidence": 0,
                        "category": "Error",
                    }

            except requests.exceptions.Timeout:
                if attempt < retries - 1:
                    time.sleep(2)
                    continue

                return {
                    "description": "Request timed out.",
                    "confidence": 0,
                    "category": "Timeout",
                }

            except requests.exceptions.ConnectionError:
                if attempt < retries - 1:
                    time.sleep(2)
                    continue

                return {
                    "description": "Connection error.",
                    "confidence": 0,
                    "category": "Network Error",
                }

            except Exception as e:
                return {
                    "description": str(e),
                    "confidence": 0,
                    "category": "Error",
                }

        return {
            "description": "Maximum retries exceeded.",
            "confidence": 0,
            "category": "Error",
        }

    def classify_issue(self, text):
        """Classify detected issue"""

        text = text.lower()

        leak_keywords = [
            "leak", "water", "drip", "dripping",
            "wet", "moisture", "puddle"
        ]

        blockage_keywords = [
            "block", "blocked", "clog",
            "clogged", "obstruction", "jam"
        ]

        broken_keywords = [
            "crack", "cracked", "break",
            "broken", "damage", "damaged",
            "fracture", "burst"
        ]

        normal_keywords = [
            "normal", "good", "fine",
            "clear", "clean", "okay"
        ]

        if any(word in text for word in leak_keywords):
            return "Leak"

        if any(word in text for word in blockage_keywords):
            return "Blockage"

        if any(word in text for word in broken_keywords):
            return "Broken Pipe"

        if any(word in text for word in normal_keywords):
            return "Normal"

        return "Unknown"