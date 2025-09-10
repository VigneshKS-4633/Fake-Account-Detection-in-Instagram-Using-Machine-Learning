#!/usr/bin/env python3
"""
Test script for the new URL-based Instagram fake account detection feature.
This script tests the backend functionality without requiring actual Instagram API calls.
"""

import json
import requests
import sys

def test_url_endpoint():
    """Test the /check_url endpoint with a mock URL"""
    
    # Test URL (this will fail gracefully since it's not a real Instagram profile)
    test_url = "https://www.instagram.com/test_user_123/"
    
    print("Testing URL-based detection feature...")
    print(f"Test URL: {test_url}")
    
    try:
        # Make request to the endpoint
        response = requests.post(
            'http://localhost:5000/check_url',
            json={
                'url': test_url,
                'model': 'best'
            },
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ URL endpoint is working!")
            print(f"Response: {json.dumps(result, indent=2)}")
        else:
            print(f"❌ Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the server. Make sure the Flask app is running.")
        print("Run: python app.py")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_app_running():
    """Test if the main app is running"""
    try:
        response = requests.get('http://localhost:5000/', timeout=5)
        if response.status_code == 200:
            print("✅ Flask app is running")
            return True
        else:
            print("❌ Flask app returned unexpected status code")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Flask app is not running")
        return False
    except Exception as e:
        print(f"❌ Error checking app status: {str(e)}")
        return False

if __name__ == "__main__":
    print("Instagram Fake Account Detection - URL Feature Test")
    print("=" * 50)
    
    # Check if app is running
    if not test_app_running():
        print("\nPlease start the Flask app first:")
        print("python app.py")
        sys.exit(1)
    
    print("\nTesting URL-based detection...")
    test_url_endpoint()
    
    print("\nTest completed!")
    print("\nTo test with a real Instagram URL:")
    print("1. Start the Flask app: python app.py")
    print("2. Open http://localhost:5000 in your browser")
    print("3. Paste a real Instagram profile URL in the URL-based detection section")
