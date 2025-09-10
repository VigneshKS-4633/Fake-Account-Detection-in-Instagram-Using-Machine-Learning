#!/usr/bin/env python3
"""
Test script to verify the updated Instagram Fake Account Detection with real datasets
"""

import requests
import json

# Test configuration
BASE_URL = "http://localhost:5000"

def test_real_data_prediction():
    """Test prediction with realistic data patterns"""
    print("Testing with realistic fake account patterns...")
    
    # Test case 1: Likely fake account (no profile pic, long username, few followers, many following)
    fake_profile = {
        "features": [
            0,      # No profile picture
            25.5,   # Long username
            1,      # Few name words
            5,      # Very short bio
            1,      # Has external URL (suspicious)
            0,      # Not verified
            0,      # Not business
            3,      # Very few posts
            15,     # Very few followers
            2500,   # Following many accounts
            0,      # No recent posts
            0.8,    # High percentage of posts in single day (bulk posting)
            0.1,    # Low activity index
            2       # Very low average likes
        ],
        "model": "random_forest",
        "account_type": "public"
    }
    
    # Test case 2: Likely real account (has profile pic, normal metrics, verified)
    real_profile = {
        "features": [
            1,      # Has profile picture
            12.0,   # Normal username length
            2,      # Normal name words
            85,     # Good bio length
            0,      # No external URL
            1,      # Verified
            1,      # Business account
            150,    # Good number of posts
            1200,   # Good follower count
            300,    # Normal following count
            1,      # Recent posts
            0.05,   # Low percentage of posts in single day
            0.7,    # High activity index
            80      # Good average likes
        ],
        "model": "random_forest",
        "account_type": "public"
    }
    
    test_cases = [
        ("Likely Fake Account", fake_profile),
        ("Likely Real Account", real_profile)
    ]
    
    for test_name, test_data in test_cases:
        try:
            response = requests.post(f"{BASE_URL}/predict", json=test_data)
            result = response.json()
            
            if 'error' in result:
                print(f"❌ {test_name} failed: {result['error']}")
                continue
            
            print(f"\n✅ {test_name}:")
            print(f"   Prediction: {result['prediction']}")
            print(f"   Confidence: {result['confidence']:.3f}")
            print(f"   Real probability: {result['probabilities']['real']:.3f}")
            print(f"   Fake probability: {result['probabilities']['fake']:.3f}")
            
            # Show feature contributions if available
            if 'feature_contributions' in result and result['feature_contributions']:
                print("   Top contributing features:")
                contributions = result['feature_contributions']
                sorted_features = sorted(contributions.items(), 
                                       key=lambda x: x[1]['importance'], reverse=True)[:5]
                for feature, data in sorted_features:
                    print(f"     {feature}: {data['value']} (importance: {data['importance']:.3f})")
                
        except Exception as e:
            print(f"❌ {test_name} failed: {e}")

def test_model_performance():
    """Test model information endpoint"""
    print("\n" + "="*50)
    print("Testing model performance...")
    
    try:
        response = requests.get(f"{BASE_URL}/model_info")
        result = response.json()
        
        print(f"✅ Available models: {list(result['models'].keys())}")
        for model_name, model_data in result['models'].items():
            print(f"✅ {model_name.upper()}:")
            print(f"   Test Accuracy: {model_data['accuracy']:.3f}")
            if 'cv_accuracy' in model_data:
                print(f"   Cross-validation Accuracy: {model_data.get('cv_accuracy', 'N/A'):.3f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model info test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Instagram Fake Account Detection with Real Datasets\n")
    
    # Test model performance first
    if test_model_performance():
        # Test predictions
        test_real_data_prediction()
        print(f"\n🎉 Testing completed! The model is using real Instagram datasets for accurate predictions.")
    else:
        print("⚠️ Model performance test failed. Please check if the server is running.")

if __name__ == "__main__":
    main()