import pandas as pd
import numpy as np
import json

def generate_instagram_dataset(n_samples=1000, save_csv=True):
    """
    Generate a realistic Instagram fake account detection dataset
    
    Features:
    - profile_pic: Has profile picture (0/1)
    - username_length: Length of username (float)
    - fullname_words: Number of words in full name (int)
    - bio_length: Length of bio (int)
    - external_url: Has external URL (0/1)
    - private: Is private account (0/1)
    - verified: Is verified (0/1)
    - business: Is business account (0/1)
    - posts: Number of posts (int)
    - followers: Number of followers (int)
    - following: Number of following (int)
    - last_post_recent: Posted recently (0/1) - Public only
    - posts_single_day_pct: Percentage of posts in single day (float) - Public only
    - activity_index: Activity score (float) - Public only
    - avg_likes: Average likes per post (float) - Public only
    - fake: Target variable (0/1)
    """
    
    np.random.seed(42)
    
    # Generate basic features
    data = {
        'profile_pic': np.random.choice([0, 1], n_samples, p=[0.15, 0.85]),
        'username_length': np.random.normal(12, 4, n_samples).clip(3, 30),
        'fullname_words': np.random.poisson(2, n_samples).clip(0, 8),
        'bio_length': np.random.exponential(50, n_samples).clip(0, 150),
        'external_url': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'private': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'verified': np.random.choice([0, 1], n_samples, p=[0.95, 0.05]),
        'business': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'posts': np.random.poisson(100, n_samples).clip(0, 5000),
        'followers': np.random.exponential(500, n_samples).clip(0, 100000),
        'following': np.random.exponential(300, n_samples).clip(0, 7500),
        'last_post_recent': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]),
        'posts_single_day_pct': np.random.beta(2, 8, n_samples).clip(0, 1),
        'activity_index': np.random.beta(3, 2, n_samples).clip(0, 1),
        'avg_likes': np.random.exponential(50, n_samples).clip(0, 10000)
    }
    
    df = pd.DataFrame(data)
    
    # Generate realistic fake account patterns
    fake_indicators = (
        0.4 * (1 - df['profile_pic']) +  # No profile pic increases fake probability
        0.2 * (df['username_length'] > 20) +  # Very long usernames
        0.15 * (df['bio_length'] < 10) +  # Very short bios
        0.1 * (df['followers'] < 50) +  # Very few followers
        0.1 * (df['following'] > 2000) +  # Following too many
        0.15 * (1 - df['verified']) +  # Not verified
        0.1 * (df['posts'] < 10) +  # Very few posts
        0.2 * (df['posts_single_day_pct'] > 0.5) +  # Bulk posting
        0.15 * (df['activity_index'] < 0.2)  # Low activity
    )
    
    # Add some randomness and clip probabilities
    fake_prob = (fake_indicators + np.random.normal(0, 0.1, n_samples)).clip(0, 0.8)
    df['fake'] = np.random.binomial(1, fake_prob, n_samples)
    
    # Add some realistic correlations
    # Verified accounts are less likely to be fake
    verified_mask = df['verified'] == 1
    df.loc[verified_mask, 'fake'] = np.random.binomial(1, 0.05, verified_mask.sum())
    
    # Business accounts with many followers are less likely to be fake
    business_mask = (df['business'] == 1) & (df['followers'] > 1000)
    df.loc[business_mask, 'fake'] = np.random.binomial(1, 0.1, business_mask.sum())
    
    if save_csv:
        df.to_csv('instagram_dataset.csv', index=False)
        print(f"Dataset saved to instagram_dataset.csv")
        print(f"Total samples: {len(df)}")
        print(f"Fake accounts: {df['fake'].sum()} ({df['fake'].mean()*100:.1f}%)")
        print(f"Real accounts: {(1-df['fake']).sum()} ({(1-df['fake']).mean()*100:.1f}%)")
    
    return df

def create_feature_descriptions():
    """Create a JSON file with feature descriptions"""
    descriptions = {
        "profile_pic": {
            "description": "Whether the account has a profile picture",
            "type": "binary",
            "values": {"0": "No profile picture (default)", "1": "Has profile picture"}
        },
        "username_length": {
            "description": "Number of characters in the username",
            "type": "numeric",
            "range": "3-30 characters"
        },
        "fullname_words": {
            "description": "Number of words in the full name/display name",
            "type": "numeric",
            "range": "0-8 words"
        },
        "bio_length": {
            "description": "Number of characters in the bio/description",
            "type": "numeric",
            "range": "0-150 characters"
        },
        "external_url": {
            "description": "Whether the bio contains an external URL",
            "type": "binary",
            "values": {"0": "No external URL", "1": "Has external URL"}
        },
        "private": {
            "description": "Whether the account is set to private",
            "type": "binary",
            "values": {"0": "Public account", "1": "Private account"}
        },
        "verified": {
            "description": "Whether the account has a verification badge",
            "type": "binary",
            "values": {"0": "Not verified", "1": "Verified"}
        },
        "business": {
            "description": "Whether the account is a business account",
            "type": "binary",
            "values": {"0": "Personal account", "1": "Business account"}
        },
        "posts": {
            "description": "Total number of posts on the account",
            "type": "numeric",
            "range": "0-5000+ posts"
        },
        "followers": {
            "description": "Number of followers",
            "type": "numeric",
            "range": "0-100000+ followers"
        },
        "following": {
            "description": "Number of accounts being followed",
            "type": "numeric",
            "range": "0-7500+ following"
        },
        "last_post_recent": {
            "description": "Whether the account posted in the last 7 days (Public accounts only)",
            "type": "binary",
            "values": {"0": "No recent posts", "1": "Posted recently"}
        },
        "posts_single_day_pct": {
            "description": "Percentage of total posts made in a single day (Public accounts only)",
            "type": "numeric",
            "range": "0.0-1.0 (0-100%)"
        },
        "activity_index": {
            "description": "Overall activity score based on posting frequency and engagement (Public accounts only)",
            "type": "numeric",
            "range": "0.0-1.0 (low to high activity)"
        },
        "avg_likes": {
            "description": "Average number of likes per post (Public accounts only)",
            "type": "numeric",
            "range": "0-10000+ likes"
        },
        "fake": {
            "description": "Target variable indicating if the account is fake",
            "type": "binary",
            "values": {"0": "Real account", "1": "Fake account"}
        }
    }
    
    with open('feature_descriptions.json', 'w') as f:
        json.dump(descriptions, f, indent=2)
    
    print("Feature descriptions saved to feature_descriptions.json")
    return descriptions

if __name__ == "__main__":
    # Generate dataset
    df = generate_instagram_dataset(1000)
    
    # Create feature descriptions
    descriptions = create_feature_descriptions()
    
    # Display basic statistics
    print("\nDataset Statistics:")
    print(df.describe())
    
    print("\nFeature Correlations with Fake Label:")
    correlations = df.corr()['fake'].sort_values(key=abs, ascending=False)
    for feature, corr in correlations.items():
        if feature != 'fake':
            print(f"{feature}: {corr:.3f}")