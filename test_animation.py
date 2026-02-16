import requests
import json

# Test the decompose endpoint for multi-step animations
BASE_URL = "http://localhost:5000/api"

def test_decompose():
    print("Testing /decompose endpoint for multi-step animations...")
    url = f"{BASE_URL}/decompose"
    payload = {"topic": "neural networks"}

    try:
        response = requests.post(url, json=payload)
        if response.status_code == 200:
            data = response.json()
            print("Decompose Success!")

            # Check if animation_steps are present
            if "animation_steps" in data:
                steps = data["animation_steps"]
                print(f"Found {len(steps)} animation steps")

                for i, step in enumerate(steps):
                    print(f"Step {i+1}: {step.get('title', 'No title')}")
                    if "svg_animation" in step:
                        print(f"  SVG animation length: {len(step['svg_animation'])} characters")
                    else:
                        print("  No SVG animation found")

                # Check total_steps
                total_steps = data.get("total_steps", 0)
                print(f"Total steps: {total_steps}")

                return True
            else:
                print("No animation_steps found in response")
                return False
        else:
            print(f"Decompose Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"Request failed: {e}")
        return False

if __name__ == "__main__":
    success = test_decompose()
    if success:
        print("\n=== ANIMATION TEST: SUCCESS ===")
    else:
        print("\n=== ANIMATION TEST: FAILED ===")
