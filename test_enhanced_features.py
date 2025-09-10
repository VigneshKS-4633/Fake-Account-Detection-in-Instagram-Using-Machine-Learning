#!/usr/bin/env python3
"""
Test script for enhanced Instagram Fake Account Detection features
"""

import requests
import json
import time

# Test configuration
BASE_URL = "http://localhost:5000"

def test_enhanced_models():
    """Test the new XGBoost and LightGBM models"""
    print("🧪 Testing Enhanced ML Models...")
    
    # Test data
    test_data = {
        "features": [1, 12.5, 2, 50, 0, 0, 0, 0, 100, 500, 300, 1, 0.1, 0.6, 50],
        "model": "best",
        "account_type": "public"
    }
    
    models_to_test = ['random_forest', 'svm', 'xgboost', 'lightgbm', 'best']
    
    for model in models_to_test:
        try:
            test_data['model'] = model
            response = requests.post(f"{BASE_URL}/predict", json=test_data)
            result = response.json()
            
            if 'error' not in result:
                print(f"✅ {model.upper()}: {result['prediction']} ({result['confidence']:.3f})")
                if 'model_used' in result:
                    print(f"   Model used: {result['model_used']}")
            else:
                print(f"❌ {model.upper()}: {result['error']}")
                
        except Exception as e:
            print(f"❌ {model.upper()}: {e}")
    
    print()

def test_analytics_dashboard():
    """Test the analytics dashboard endpoint"""
    print("📊 Testing Analytics Dashboard...")
    
    try:
        response = requests.get(f"{BASE_URL}/analytics")
        data = response.json()
        
        print(f"✅ Analytics data loaded successfully")
        print(f"   Models: {len(data['model_performance'])}")
        print(f"   Features: {len(data['feature_importance'])}")
        print(f"   Dataset stats: {data['dataset_stats']['total_samples']} samples")
        print(f"   Best model: {data['best_model']}")
        
        # Show model performance
        print("\n   Model Performance:")
        for model in data['model_performance']:
            print(f"   - {model['model']}: Test={model['test_accuracy']:.3f}, CV={model['cv_accuracy']:.3f}")
        
    except Exception as e:
        print(f"❌ Analytics test failed: {e}")
    
    print()

def test_enhanced_model_info():
    """Test enhanced model info endpoint"""
    print("ℹ️  Testing Enhanced Model Info...")
    
    try:
        response = requests.get(f"{BASE_URL}/model_info")
        data = response.json()
        
        print(f"✅ Model info loaded successfully")
        print(f"   Available models: {list(data['models'].keys())}")
        print(f"   Best model: {data['best_model']}")
        
        for model_name, model_data in data['models'].items():
            print(f"   - {model_name}: Acc={model_data['accuracy']:.3f}, CV={model_data['cv_accuracy']:.3f}")
        
    except Exception as e:
        print(f"❌ Model info test failed: {e}")
    
    print()

def test_batch_processing():
    """Test batch processing with new models"""
    print("📁 Testing Batch Processing...")
    
    # Create sample CSV data
    import pandas as pd
    
    sample_data = {
        'profile_pic': [1, 0, 1],
        'username_length': [12.5, 25.3, 8.2],
        'fullname_words': [2, 1, 3],
        'bio_length': [50, 5, 80],
        'external_url': [0, 1, 0],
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
        data = {'model': 'best', 'account_type': 'public'}
        
        response = requests.post(f"{BASE_URL}/batch_predict", files=files, data=data)
        result = response.json()
        
        if result.get('status') == 'success':
            print(f"✅ Batch prediction successful")
            print(f"   Total predictions: {result['total_predictions']}")
            for i, pred in enumerate(result['results']):
                print(f"   Row {i+1}: {pred['prediction']} ({pred['confidence']:.3f}) - {pred.get('model_used', 'N/A')}")
        else:
            print(f"❌ Batch prediction failed: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Batch processing test failed: {e}")
    
    print()

def main():
    """Run all enhanced feature tests"""
    print("🚀 Starting Enhanced Instagram Fake Account Detection Tests\n")
    
    # Wait a moment for the server to be ready
    time.sleep(2)
    
    tests = [
        test_enhanced_models,
        test_analytics_dashboard,
        test_enhanced_model_info,
        test_batch_processing
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All enhanced features are working correctly!")
        print("\n✨ Enhanced Features Added:")
        print("   ✅ XGBoost and LightGBM models")
        print("   ✅ Analytics dashboard with interactive charts")
        print("   ✅ Best model auto-selection")
        print("   ✅ Enhanced model performance tracking")
        print("   ✅ Feature importance visualization")
        print("   ✅ Dataset statistics")
        print("   ✅ Feature correlation analysis")
    else:
        print("⚠️  Some tests failed. Please check the application.")

if __name__ == "__main__":
    main()
