"""Save a cdep.ro page to a file to look at its HTML architecture
Usage: python save_page.py URL OUTPUT_FILE
"""

import sys
import requests

url, output = sys.argv[1], sys.argv[2]
response = requests.get(url, timeout=30)

# stop the script with error if page returns 404 or another error code
response.raise_for_status() 

with open(output, "wb") as f:
    f.write(response.content)
    
print(f"Saved {len(response.content)} bytes from {url} to {output}")