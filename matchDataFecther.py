import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import requests

# 1. The target URL you want to scrape (can include /metrics, it will clean it up)
browser_url = "https://worldaces.site/match/ae1ad917-a541-4b46-b2c8-2252bd1ac401/metrics"

# 2. Clean the URL and format it for the API using Regex
match = re.search(r"/match/([a-f0-9-]+)", browser_url)
if not match:
    raise ValueError("Could not find a valid match ID in the URL.")

match_id = match.group(1)
api_url = f"https://api.worldaces.site/match/{match_id}"

# 3. Setup Headless Chrome Browser
options = webdriver.ChromeOptions()
options.add_argument("--headless")  # Runs without opening a physical window
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

try:
    # Navigate to the site so localStorage becomes accessible
    driver.get(browser_url)
    
    # Execute JavaScript to extract the token directly from localStorage
    js_script = "return JSON.parse(localStorage['vb_sim_auth'])['tokens']['accessToken'];"
    access_token = driver.execute_script(js_script)
    
    print(f"Successfully extracted token: {access_token[:10]}...")

    # 4. Make the API request using Python requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
    
    response = requests.get(api_url, headers=headers)
    
    if response.status_code == 200:
        match_data = response.json()
        print("Data retrieved successfully!")
        print(json.dumps(match_data, indent=2))  # Pretty print the JSON
    else:
        print(f"API Error ({response.status_code}): {response.text}")

finally:
    driver.quit()