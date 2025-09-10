# Instagram Fake Account Detection

A comprehensive full-stack web application that uses machine learning to detect fake Instagram accounts based on profile features and activity patterns. Built with Flask, scikit-learn, and modern web technologies.

## 🚀 Features

- **Real-time URL Detection**: Paste Instagram profile URLs for instant fake account analysis
- **Multiple ML Models**: Random Forest, SVM, XGBoost, and LightGBM classifiers with performance comparison
- **Account Type Support**: Handles both public and private Instagram account analysis
- **Interactive Web Interface**: Clean, responsive UI with real-time predictions
- **Confidence Scoring**: Detailed probability scores for each prediction
- **Batch Processing**: CSV upload support for analyzing multiple profiles
- **Feature Importance**: Visualization of key indicators affecting predictions
- **Sample Data Generation**: Built-in dataset generator for testing and demonstration
- **Docker Ready**: Containerized deployment for easy scaling

## 🛠 Tech Stack

- **Backend**: Python 3.9+, Flask, scikit-learn
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **ML Libraries**: pandas, numpy, matplotlib, seaborn
- **Instagram Integration**: instaloader, requests, beautifulsoup4
- **Deployment**: Docker, Gunicorn
- **Styling**: Font Awesome icons, responsive CSS Grid/Flexbox

## 📊 Dataset Schema

### Private Accounts (11 features)
| Feature | Type | Description |
|---------|------|-------------|
| `profile_pic` | Binary (0/1) | Has profile picture |
| `username_length` | Float | Number of characters in username |
| `fullname_words` | Integer | Number of words in full name |
| `bio_length` | Integer | Number of characters in bio |
| `external_url` | Binary (0/1) | Has external URL in bio |
| `private` | Binary (0/1) | Account is private |
| `verified` | Binary (0/1) | Account is verified |
| `business` | Binary (0/1) | Business account type |
| `posts` | Integer | Total number of posts |
| `followers` | Integer | Number of followers |
| `following` | Integer | Number of accounts following |

### Public Accounts (Additional 4 features)
| Feature | Type | Description |
|---------|------|-------------|
| `last_post_recent` | Binary (0/1) | Posted in last 7 days |
| `posts_single_day_pct` | Float (0-1) | Percentage of posts made in single day |
| `activity_index` | Float (0-1) | Overall activity score |
| `avg_likes` | Float | Average likes per post |

## 🚀 Quick Start

### Local Development

1. **Clone and setup**:
```bash
git clone <repository-url>
cd instagram-fake-detection
pip install -r requirements.txt
```

2. **Generate sample data**:
```bash
python data_generator.py
```

3. **Run the application**:
```bash
python app.py
```

4. **Open browser**: Navigate to http://localhost:5000

### Docker Deployment

1. **Build and run with Docker Compose**:
```bash
docker-compose up --build
```

2. **Or build manually**:
```bash
docker build -t instagram-detector .
docker run -p 5000:5000 instagram-detector
```

## 📡 API Endpoints

### URL-based Detection
```http
POST /check_url
Content-Type: application/json

{
  "url": "https://www.instagram.com/username/",
  "model": "best"
}
```

### Single Prediction
```http
POST /predict
Content-Type: application/json

{
  "features": [1, 12.5, 2, 50, 0, 0, 0, 0, 100, 500, 300, 1, 0.1, 0.6, 50],
  "model": "random_forest",
  "account_type": "public"
}
```

### Batch Prediction
```http
POST /batch_predict
Content-Type: multipart/form-data

file: <csv_file>
model: random_forest
account_type: public
```

### Model Information
```http
GET /model_info
```

### Sample Data Download
```http
GET /generate_sample_data
```

## 🎯 Usage Examples

### Web Interface
1. **URL-based Analysis**: Paste an Instagram profile URL and click "Check Account" for instant analysis
2. **Single Analysis**: Fill out the profile form and click "Analyze Account"
3. **Batch Analysis**: Upload a CSV file with profile data for bulk predictions
4. **Model Comparison**: Switch between Random Forest, SVM, XGBoost, and LightGBM models
5. **Account Types**: Toggle between public and private account analysis

### CSV Format for Batch Upload
```csv
profile_pic,username_length,fullname_words,bio_length,external_url,private,verified,business,posts,followers,following,last_post_recent,posts_single_day_pct,activity_index,avg_likes
1,12.5,2,50,0,0,0,0,100,500,300,1,0.1,0.6,50
0,25.3,1,5,1,1,0,0,5,20,2000,0,0.8,0.1,2
```

## 🧠 Machine Learning Details

### Model Performance
- **Random Forest**: ~85-90% accuracy with feature importance analysis
- **SVM**: ~80-85% accuracy with probability estimates
- **Cross-validation**: 5-fold validation for robust performance metrics

### Key Fake Account Indicators
1. **No Profile Picture** (-36% correlation with real accounts)
2. **Not Verified** (-11% correlation with real accounts)  
3. **No External URL** (-10% correlation with real accounts)
4. **Low Follower Count** (-8% correlation with real accounts)
5. **Short Bio Length** (-7% correlation with real accounts)

### Feature Engineering
- Normalized numerical features for better model performance
- Balanced dataset generation with realistic fake account patterns
- Correlation analysis for feature selection optimization

## 🏗 Project Structure

```
instagram-fake-detection/
├── app.py                 # Main Flask application
├── data_generator.py      # Dataset generation utilities
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── README.md             # Project documentation
├── feature_descriptions.json  # Feature metadata
├── instagram_dataset.csv # Generated sample dataset
├── templates/
│   └── index.html        # Main web interface
└── static/
    ├── css/
    │   └── style.css     # Application styles
    └── js/
        └── script.js     # Frontend JavaScript
```

## 🔧 Configuration

### Environment Variables
- `FLASK_ENV`: Set to 'development' or 'production'
- `FLASK_DEBUG`: Enable/disable debug mode
- `PORT`: Application port (default: 5000)

### Model Parameters
- Random Forest: 100 estimators, random_state=42
- SVM: RBF kernel, probability=True, random_state=42
- Train/Test Split: 80/20 with stratification

## 🚀 Deployment Options

### Heroku
```bash
# Add Procfile
echo "web: gunicorn app:app" > Procfile
git add . && git commit -m "Deploy to Heroku"
heroku create your-app-name
git push heroku main
```

### AWS/GCP/Azure
Use the provided Dockerfile for container-based deployment on any cloud platform.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Instagram for inspiration on social media analytics
- Scikit-learn community for excellent ML tools
- Flask community for the lightweight web framework