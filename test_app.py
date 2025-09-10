#!/usr/bin/env python3
"""
Test script for Instagram Fake Account Detection API
"""

import requests
import json
import pandas as pd

# Test configuration
BASE_URL = "http://localhost:5000"

def test_single_prediction():
    """Test single profile prediction"""
    print("Testing single prediction...")
    
    # Sample profile data (public account)
    test_data = {
        "features": [1, 12.5, 2, 50, 0, 0, 0, 0, 100, 500, 300, 1, 0.1, 0.6, 50],
        "model": "random_forest",
        "account_type": "public"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/predict", json=test_data)
        result = response.json()
        
        print(f"✅ Prediction: {result['prediction']}")
        print(f"✅ Confidence: {result['confidence']:.3f}")
        print(f"✅ Real probability: {result['probabilities']['real']:.3f}")
        print(f"✅ Fake probability: {result['probabilities']['fake']:.3f}")
        return True
        
    except Exception as e:
        print(f"❌ Single prediction test failed: {e}")
        return False

def test_model_info():
    """Test model information endpoint"""
    print("\nTesting model info...")
    
    try:
        response = requests.get(f"{BASE_URL}/model_info")
        result = response.json()
        
        print(f"✅ Available models: {list(result['models'].keys())}")
        for model_name, model_data in result['models'].items():
            print(f"✅ {model_name} accuracy: {model_data['accuracy']:.3f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model info test failed: {e}")
        return False

def test_private_account():
    """Test private account prediction"""
    print("\nTesting private account prediction...")
    
    # Sample private account data (only first 11 features)
    test_data = {
        "features": [0, 25.3, 1, 5, 1, 1, 0, 0, 5, 20, 2000],
        "model": "random_forest",
        "account_type": "private"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/predict", json=test_data)
        result = response.json()
        
        print(f"✅ Private account prediction: {result['prediction']}")
        print(f"✅ Confidence: {result['confidence']:.3f}")
        return True
        
    except Exception as e:
        print(f"❌ Private account test failed: {e}")
        return False

def test_batch_prediction():
    """Test batch prediction with CSV"""
    print("\nTesting batch prediction...")
    
    # Create sample CSV data
    sample_data = {
        'profile_pic': [1, 0, 1],
        'username_length': [12.5, 25.3, 8.2],
        'fullname_words': [2, 1, 3],
        'bio_length': [50, 5, 80],
        'external_url': [0, 1, 0],
        'private': [0, 1, 0],
        'verified': [0, 0, 1],
        'business': [0, 0, 1],
        'posts': [100, 5, 200],
        'followers': [500, 20, 1500],
        'following': [300, 2000, 400],
        'last_post_recent': [1, 0, 1],
        'posts_single_day_pct': [0.1, 0.8, 0.05],
        'activity_index': [0.6, 0.1, 0.8],
        'avg_likes': [50, 2, 150]
    }
    
    df = pd.DataFrame(sample_data)
    csv_content = df.to_csv(index=False)
    
    try:
        files = {'file': ('test_data.csv', csv_content, 'text/csv')}
        data = {'model': 'random_forest', 'account_type': 'public'}
        
        response = requests.post(f"{BASE_URL}/batch_predict", files=files, data=data)
        result = response.json()
        
        if result.get('status') == 'success':
            print(f"✅ Batch prediction successful")
            print(f"✅ Total predictions: {result['total_predictions']}")
            for i, pred in enumerate(result['results']):
                print(f"   Row {i+1}: {pred['prediction']} ({pred['confidence']:.3f})")
            return True
        else:
            print(f"❌ Batch prediction failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Batch prediction test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Starting Instagram Fake Account Detection API Tests\n")
    
    tests = [
        test_single_prediction,
        test_model_info,
        test_private_account,
        test_batch_prediction
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The API is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the application.")

if __name__ == "__main__":
    main()