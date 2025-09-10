
from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_class_weight
import xgboost as xgb
import lightgbm as lgb
import pickle
import os
import json
import plotly.graph_objs as go
import plotly.utils
from datetime import datetime
import sqlite3
import instaloader
import requests
import re
from urllib.parse import urlparse
import time

app = Flask(__name__)

class InstagramFakeDetector:
    def __init__(self):
        self.models = {}
        self.feature_names = [
            'profile_pic', 'username_length', 'fullname_words', 'bio_length',
            'external_url', 'verified', 'business', 'posts',
            'followers', 'following', 'last_post_recent', 'posts_single_day_pct',
            'activity_index', 'avg_likes'
        ]
        self.private_features = self.feature_names[:10]
        self.model_performance_history = []
        
    def load_real_datasets(self):
        """Load the actual datasets from resources folder"""
        try:
            # Load NewDataset.csv (has public account features)
            new_df = pd.read_csv('resources/NewDataset.csv')
            
            # Rename columns to match our feature names
            new_df.columns = [
                'profile_pic', 'username_length', 'fullname_words', 'bio_length',
                'external_url', 'verified', 'business', 'posts', 'followers', 'following',
                'last_post_recent', 'posts_single_day_pct', 'activity_index', 'avg_likes', 'fake'
            ]
            
            # Load OldDataSet.csv (has private field but no public features)
            old_df = pd.read_csv('resources/OldDataSet.csv')
            
            # Rename columns to match our feature names
            old_df.columns = [
                'profile_pic', 'username_length', 'fullname_words', 'bio_length',
                'external_url', 'private', 'verified', 'business', 'posts', 'followers', 'following', 'fake'
            ]
            
            # For old dataset, add missing public features with default values
            old_df['last_post_recent'] = 0
            old_df['posts_single_day_pct'] = 0.0
            old_df['activity_index'] = 0.5
            old_df['avg_likes'] = old_df['followers'] * 0.05
            
            # Remove the private column from old dataset to match new dataset structure
            old_df = old_df.drop('private', axis=1)
            
            # Combine both datasets
            combined_df = pd.concat([new_df, old_df], ignore_index=True)
            
            # Clean the data
            combined_df = combined_df.dropna()
            
            # Ensure all numeric columns are properly typed
            numeric_columns = ['username_length', 'fullname_words', 'bio_length', 'posts', 
                             'followers', 'following', 'posts_single_day_pct', 'activity_index', 'avg_likes']
            for col in numeric_columns:
                combined_df[col] = pd.to_numeric(combined_df[col], errors='coerce')
            
            # Remove any rows with NaN values after conversion
            combined_df = combined_df.dropna()
            
            print(f"Loaded combined dataset with {len(combined_df)} samples")
            print(f"Fake accounts: {combined_df['fake'].sum()} ({combined_df['fake'].mean()*100:.1f}%)")
            print(f"Real accounts: {(1-combined_df['fake']).sum()} ({(1-combined_df['fake']).mean()*100:.1f}%)")
            
            return combined_df
            
        except Exception as e:
            print(f"Error loading datasets: {e}")
            return self.generate_sample_data()
    
    def generate_sample_data(self, n_samples=1000):
        """Generate sample dataset as fallback"""
        np.random.seed(42)
        
        # Generate features
        data = {
            'profile_pic': np.random.choice([0, 1], n_samples, p=[0.2, 0.8]),
            'username_length': np.random.normal(12, 4, n_samples),
            'fullname_words': np.random.poisson(2, n_samples),
            'bio_length': np.random.exponential(50, n_samples),
            'external_url': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
            'verified': np.random.choice([0, 1], n_samples, p=[0.95, 0.05]),
            'business': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
            'posts': np.random.poisson(100, n_samples),
            'followers': np.random.exponential(500, n_samples),
            'following': np.random.exponential(300, n_samples),
            'last_post_recent': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),
            'posts_single_day_pct': np.random.beta(2, 8, n_samples),
            'activity_index': np.random.beta(3, 2, n_samples),
            'avg_likes': np.random.exponential(50, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Generate labels based on realistic patterns
        fake_prob = (
            0.3 * (1 - df['profile_pic']) +
            0.2 * (df['username_length'] > 20) +
            0.15 * (df['bio_length'] < 10) +
            0.1 * (df['followers'] < 50) +
            0.1 * (df['following'] > 1000) +
            0.15 * (1 - df['verified'])
        )
        
        df['fake'] = np.random.binomial(1, fake_prob.clip(0, 1), n_samples)
        
        return df
    
    def train_models(self):
        """Train multiple ML models including XGBoost and LightGBM"""
        # Load real datasets
        df = self.load_real_datasets()
        
        X = df[self.feature_names]
        y = df['fake']
        
        # Handle class imbalance
        class_weights = compute_class_weight('balanced', classes=np.unique(y), y=y)
        class_weight_dict = {0: class_weights[0], 1: class_weights[1]}
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        # Scale features for SVM
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Random Forest
        rf_model = RandomForestClassifier(
            n_estimators=200, 
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight=class_weight_dict,
            random_state=42
        )
        rf_model.fit(X_train, y_train)
        rf_pred = rf_model.predict(X_test)
        rf_accuracy = accuracy_score(y_test, rf_pred)
        rf_cv_scores = cross_val_score(rf_model, X, y, cv=5, scoring='accuracy')
        
        # SVM
        svm_model = SVC(
            kernel='rbf',
            C=1.0,
            gamma='scale',
            class_weight=class_weight_dict,
            probability=True, 
            random_state=42
        )
        svm_model.fit(X_train_scaled, y_train)
        svm_pred = svm_model.predict(X_test_scaled)
        svm_accuracy = accuracy_score(y_test, svm_pred)
        svm_cv_scores = cross_val_score(svm_model, X_train_scaled, y_train, cv=5, scoring='accuracy')
        
        # XGBoost
        xgb_model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            scale_pos_weight=len(y[y==0])/len(y[y==1]),
            random_state=42
        )
        xgb_model.fit(X_train, y_train)
        xgb_pred = xgb_model.predict(X_test)
        xgb_accuracy = accuracy_score(y_test, xgb_pred)
        xgb_cv_scores = cross_val_score(xgb_model, X, y, cv=5, scoring='accuracy')
        
        # LightGBM
        lgb_model = lgb.LGBMClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            class_weight='balanced',
            random_state=42
        )
        lgb_model.fit(X_train, y_train)
        lgb_pred = lgb_model.predict(X_test)
        lgb_accuracy = accuracy_score(y_test, lgb_pred)
        lgb_cv_scores = cross_val_score(lgb_model, X, y, cv=5, scoring='accuracy')
        
        self.models = {
            'random_forest': {
                'model': rf_model,
                'accuracy': rf_accuracy,
                'cv_accuracy': rf_cv_scores.mean(),
                'feature_importance': rf_model.feature_importances_,
                'scaler': None
            },
            'svm': {
                'model': svm_model,
                'accuracy': svm_accuracy,
                'cv_accuracy': svm_cv_scores.mean(),
                'feature_importance': None,
                'scaler': scaler
            },
            'xgboost': {
                'model': xgb_model,
                'accuracy': xgb_accuracy,
                'cv_accuracy': xgb_cv_scores.mean(),
                'feature_importance': xgb_model.feature_importances_,
                'scaler': None
            },
            'lightgbm': {
                'model': lgb_model,
                'accuracy': lgb_accuracy,
                'cv_accuracy': lgb_cv_scores.mean(),
                'feature_importance': lgb_model.feature_importances_,
                'scaler': None
            }
        }
        
        # Select best model based on cross-validation
        best_model_name = max(self.models.keys(), key=lambda x: self.models[x]['cv_accuracy'])
        self.best_model = best_model_name
        
        # Store performance history
        performance_record = {
            'timestamp': datetime.now().isoformat(),
            'models': {name: {'accuracy': data['accuracy'], 'cv_accuracy': data['cv_accuracy']} 
                      for name, data in self.models.items()},
            'best_model': best_model_name
        }
        self.model_performance_history.append(performance_record)
        
        print(f"Model Performance Summary:")
        for model_name, model_data in self.models.items():
            print(f"{model_name.upper()}: Test Acc={model_data['accuracy']:.3f}, CV Acc={model_data['cv_accuracy']:.3f}")
        print(f"Best Model: {best_model_name.upper()}")
        
    def predict(self, features, model_type='best', account_type='public'):
        """Make prediction for a single profile"""
        if model_type == 'best':
            model_type = self.best_model
        
        if model_type not in self.models:
            raise ValueError(f"Model {model_type} not found")
        
        model_info = self.models[model_type]
        model = model_info['model']
        scaler = model_info.get('scaler')
        
        # Ensure we have the right number of features
        if len(features) < len(self.feature_names):
            while len(features) < len(self.feature_names):
                features.append(0)
        
        feature_array = np.array(features[:len(self.feature_names)]).reshape(1, -1)
        
        # Apply scaling if needed (for SVM)
        if scaler is not None:
            feature_array = scaler.transform(feature_array)
        
        prediction = model.predict(feature_array)[0]
        probability = model.predict_proba(feature_array)[0]
        
        # Get feature importance for explanation
        feature_contributions = {}
        if model_info['feature_importance'] is not None:
            importance = model_info['feature_importance']
            for i, feature_name in enumerate(self.feature_names):
                if i < len(features):
                    feature_contributions[feature_name] = {
                        'value': features[i],
                        'importance': float(importance[i])
                    }
        
        return {
            'prediction': 'Fake' if prediction == 1 else 'Real',
            'confidence': float(max(probability)),
            'probabilities': {
                'real': float(probability[0]),
                'fake': float(probability[1])
            },
            'feature_contributions': feature_contributions,
            'model_used': model_type
        }

# Initialize detector
detector = InstagramFakeDetector()

# Initialize Instagram loader
L = instaloader.Instaloader()

def extract_username_from_url(url):
    """Extract username from Instagram URL"""
    try:
        # Handle various Instagram URL formats
        if 'instagram.com' in url:
            # Remove trailing slash and get the last part
            username = url.rstrip('/').split('/')[-1]
            # Remove query parameters if any
            username = username.split('?')[0]
            return username
        else:
            return None
    except Exception as e:
        print(f"Error extracting username: {e}")
        return None

def fetch_instagram_profile(username):
    """Fetch Instagram profile data using instaloader"""
    try:
        # Add delay to avoid rate limiting
        time.sleep(1)
        
        # Get profile
        profile = instaloader.Profile.from_username(L.context, username)
        
        # Extract features
        profile_data = {
            'username': profile.username,
            'full_name': profile.full_name,
            'biography': profile.biography,
            'followers': profile.followers,
            'following': profile.followees,
            'posts': profile.mediacount,
            'is_private': profile.is_private,
            'is_verified': profile.is_verified,
            'is_business': profile.is_business_account,
            'has_profile_pic': profile.profile_pic_url is not None,
            'external_url': profile.external_url is not None,
            'username_length': len(profile.username),
            'fullname_words': len(profile.full_name.split()) if profile.full_name else 0,
            'bio_length': len(profile.biography) if profile.biography else 0
        }
        
        # Calculate additional features for public accounts
        if not profile.is_private:
            try:
                # Get recent posts for activity analysis
                posts = list(profile.get_posts())
                if posts:
                    # Check if last post is recent (within 7 days)
                    latest_post = posts[0]
                    days_since_last_post = (datetime.now() - latest_post.date).days
                    profile_data['last_post_recent'] = 1 if days_since_last_post <= 7 else 0
                    
                    # Calculate posts in single day percentage
                    if len(posts) > 1:
                        post_dates = [post.date.date() for post in posts[:50]]  # Check last 50 posts
                        date_counts = {}
                        for date in post_dates:
                            date_counts[date] = date_counts.get(date, 0) + 1
                        
                        if date_counts:
                            max_posts_single_day = max(date_counts.values())
                            profile_data['posts_single_day_pct'] = max_posts_single_day / len(posts)
                        else:
                            profile_data['posts_single_day_pct'] = 0.0
                    else:
                        profile_data['posts_single_day_pct'] = 0.0
                    
                    # Calculate activity index based on posting frequency
                    if len(posts) > 1:
                        first_post = posts[-1]
                        days_span = (latest_post.date - first_post.date).days
                        if days_span > 0:
                            posts_per_day = len(posts) / days_span
                            profile_data['activity_index'] = min(posts_per_day / 2, 1.0)  # Normalize to 0-1
                        else:
                            profile_data['activity_index'] = 0.5
                    else:
                        profile_data['activity_index'] = 0.5
                    
                    # Calculate average likes (estimate based on followers)
                    profile_data['avg_likes'] = profile.followers * 0.05  # Rough estimate
                else:
                    # No posts available
                    profile_data['last_post_recent'] = 0
                    profile_data['posts_single_day_pct'] = 0.0
                    profile_data['activity_index'] = 0.1
                    profile_data['avg_likes'] = 0
            except Exception as e:
                print(f"Error calculating additional features: {e}")
                # Set default values for public accounts
                profile_data['last_post_recent'] = 0
                profile_data['posts_single_day_pct'] = 0.0
                profile_data['activity_index'] = 0.5
                profile_data['avg_likes'] = profile.followers * 0.05
        else:
            # Private account - set default values for public features
            profile_data['last_post_recent'] = 0
            profile_data['posts_single_day_pct'] = 0.0
            profile_data['activity_index'] = 0.5
            profile_data['avg_likes'] = profile.followers * 0.05
        
        return profile_data
        
    except instaloader.exceptions.ProfileNotExistsException:
        raise Exception("Profile not found. Please check the username.")
    except instaloader.exceptions.PrivateProfileNotFollowedException:
        raise Exception("This is a private profile and cannot be accessed.")
    except instaloader.exceptions.ConnectionException:
        raise Exception("Connection error. Please check your internet connection.")
    except Exception as e:
        raise Exception(f"Error fetching profile: {str(e)}")

def prepare_features_for_model(profile_data):
    """Convert profile data to feature vector for ML model"""
    features = [
        profile_data['has_profile_pic'],
        profile_data['username_length'],
        profile_data['fullname_words'],
        profile_data['bio_length'],
        profile_data['external_url'],
        profile_data['is_verified'],
        profile_data['is_business'],
        profile_data['posts'],
        profile_data['followers'],
        profile_data['following'],
        profile_data['last_post_recent'],
        profile_data['posts_single_day_pct'],
        profile_data['activity_index'],
        profile_data['avg_likes']
    ]
    return features

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/train', methods=['POST'])
def train_models():
    """Train the ML models"""
    try:
        detector.train_models()
        return jsonify({'status': 'success', 'message': 'Models trained successfully'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/predict', methods=['POST'])
def predict():
    """Make prediction for a single profile"""
    try:
        data = request.json
        features = data.get('features', [])
        model_type = data.get('model', 'best')
        account_type = data.get('account_type', 'public')
        
        if not detector.models:
            detector.train_models()
        
        result = detector.predict(features, model_type, account_type)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/batch_predict', methods=['POST'])
def batch_predict():
    """Handle batch predictions from CSV upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'})
        
        if not file.filename.endswith('.csv'):
            return jsonify({'error': 'Please upload a CSV file'})
        
        # Read CSV file
        df = pd.read_csv(file)
        
        if not detector.models:
            detector.train_models()
        
        model_type = request.form.get('model', 'best')
        
        results = []
        for idx, row in df.iterrows():
            try:
                # Try to map CSV columns to our feature names
                features = []
                for feature_name in detector.feature_names:
                    if feature_name in df.columns:
                        features.append(float(row[feature_name]))
                    elif feature_name == 'profile_pic' and 'Profile Pic' in df.columns:
                        features.append(float(row['Profile Pic']))
                    elif feature_name == 'username_length' and 'Nums/Length Username' in df.columns:
                        features.append(float(row['Nums/Length Username']))
                    elif feature_name == 'fullname_words' and 'Full Name Words' in df.columns:
                        features.append(float(row['Full Name Words']))
                    elif feature_name == 'bio_length' and 'Bio Length' in df.columns:
                        features.append(float(row['Bio Length']))
                    elif feature_name == 'external_url' and 'External Url' in df.columns:
                        features.append(float(row['External Url']))
                    elif feature_name == 'verified' and 'Verified' in df.columns:
                        features.append(float(row['Verified']))
                    elif feature_name == 'business' and 'Business' in df.columns:
                        features.append(float(row['Business']))
                    elif feature_name == 'posts' and '#Posts' in df.columns:
                        features.append(float(row['#Posts']))
                    elif feature_name == 'followers' and '#Followers' in df.columns:
                        features.append(float(row['#Followers']))
                    elif feature_name == 'following' and '#Following' in df.columns:
                        features.append(float(row['#Following']))
                    elif feature_name == 'last_post_recent' and 'Last Post Recent' in df.columns:
                        features.append(float(row['Last Post Recent']))
                    elif feature_name == 'posts_single_day_pct' and '%Post Single Day' in df.columns:
                        features.append(float(row['%Post Single Day']) / 100)
                    elif feature_name == 'activity_index' and 'Index of Activity' in df.columns:
                        features.append(float(row['Index of Activity']) / 100)
                    elif feature_name == 'avg_likes' and 'Average of Likes' in df.columns:
                        features.append(float(row['Average of Likes']))
                    else:
                        features.append(0.0)
                
                prediction = detector.predict(features, model_type)
                results.append({
                    'row_index': idx,
                    'prediction': prediction['prediction'],
                    'confidence': prediction['confidence'],
                    'probabilities': prediction['probabilities'],
                    'model_used': prediction['model_used']
                })
            except Exception as row_error:
                results.append({
                    'row_index': idx,
                    'prediction': 'Error',
                    'confidence': 0.0,
                    'probabilities': {'real': 0.0, 'fake': 0.0},
                    'error': str(row_error)
                })
        
        return jsonify({
            'status': 'success',
            'total_predictions': len(results),
            'results': results
        })
    
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/model_info')
def model_info():
    """Get model information and performance"""
    if not detector.models:
        detector.train_models()
    
    info = {}
    for model_name, model_data in detector.models.items():
        info[model_name] = {
            'accuracy': model_data['accuracy'],
            'cv_accuracy': model_data['cv_accuracy'],
            'feature_importance': model_data['feature_importance'].tolist() if model_data['feature_importance'] is not None else None
        }
    
    return jsonify({
        'models': info,
        'feature_names': detector.feature_names,
        'best_model': detector.best_model,
        'performance_history': detector.model_performance_history
    })

@app.route('/analytics')
def analytics():
    """Analytics dashboard endpoint"""
    if not detector.models:
        detector.train_models()
    
    # Create analytics data
    analytics_data = create_analytics_data()
    return jsonify(analytics_data)

def create_analytics_data():
    """Create analytics data for dashboard"""
    # Load dataset for analytics
    df = detector.load_real_datasets()
    
    # Model performance comparison
    model_performance = []
    for model_name, model_data in detector.models.items():
        model_performance.append({
            'model': model_name.replace('_', ' ').title(),
            'test_accuracy': model_data['accuracy'],
            'cv_accuracy': model_data['cv_accuracy']
        })
    
    # Feature importance (using best model)
    best_model_data = detector.models[detector.best_model]
    feature_importance = []
    if best_model_data['feature_importance'] is not None:
        for i, feature_name in enumerate(detector.feature_names):
            feature_importance.append({
                'feature': feature_name.replace('_', ' ').title(),
                'importance': float(best_model_data['feature_importance'][i])
            })
        feature_importance.sort(key=lambda x: x['importance'], reverse=True)
    
    # Dataset statistics
    dataset_stats = {
        'total_samples': len(df),
        'fake_accounts': int(df['fake'].sum()),
        'real_accounts': int((1 - df['fake']).sum()),
        'fake_percentage': float(df['fake'].mean() * 100),
        'real_percentage': float((1 - df['fake']).mean() * 100)
    }
    
    # Feature correlations
    correlations = df.corr()['fake'].sort_values(key=abs, ascending=False)
    feature_correlations = []
    for feature, corr in correlations.items():
        if feature != 'fake':
            feature_correlations.append({
                'feature': feature.replace('_', ' ').title(),
                'correlation': float(corr)
            })
    
    return {
        'model_performance': model_performance,
        'feature_importance': feature_importance,
        'dataset_stats': dataset_stats,
        'feature_correlations': feature_correlations,
        'best_model': detector.best_model
    }

@app.route('/check_url', methods=['POST'])
def check_instagram_url():
    """Check Instagram profile URL for fake account detection"""
    try:
        data = request.json
        instagram_url = data.get('url', '').strip()
        
        if not instagram_url:
            return jsonify({'error': 'Please provide an Instagram URL'})
        
        # Extract username from URL
        username = extract_username_from_url(instagram_url)
        if not username:
            return jsonify({'error': 'Invalid Instagram URL format'})
        
        # Fetch profile data
        profile_data = fetch_instagram_profile(username)
        
        # Prepare features for ML model
        features = prepare_features_for_model(profile_data)
        
        # Ensure models are trained
        if not detector.models:
            detector.train_models()
        
        # Get model type from request
        model_type = data.get('model', 'best')
        
        # Make prediction
        prediction_result = detector.predict(features, model_type)
        
        # Prepare response
        response_data = {
            'status': 'success',
            'username': profile_data['username'],
            'full_name': profile_data['full_name'],
            'biography': profile_data['biography'],
            'prediction': prediction_result['prediction'],
            'confidence': prediction_result['confidence'],
            'probabilities': prediction_result['probabilities'],
            'model_used': prediction_result['model_used'],
            'account_info': {
                'followers': profile_data['followers'],
                'following': profile_data['following'],
                'posts': profile_data['posts'],
                'is_private': profile_data['is_private'],
                'is_verified': profile_data['is_verified'],
                'is_business': profile_data['is_business'],
                'has_profile_pic': profile_data['has_profile_pic'],
                'external_url': profile_data['external_url'],
                'username_length': profile_data['username_length'],
                'fullname_words': profile_data['fullname_words'],
                'bio_length': profile_data['bio_length'],
                'last_post_recent': profile_data['last_post_recent'],
                'posts_single_day_pct': profile_data['posts_single_day_pct'],
                'activity_index': profile_data['activity_index'],
                'avg_likes': profile_data['avg_likes']
            }
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/generate_sample_data')
def generate_sample_data():
    """Generate and download sample dataset"""
    try:
        from data_generator import generate_instagram_dataset
        df = generate_instagram_dataset(100, save_csv=False)
        
        # Convert to CSV string
        csv_data = df.to_csv(index=False)
        
        from flask import Response
        return Response(
            csv_data,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=sample_instagram_data.csv'}
        )
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)