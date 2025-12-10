# Album 2 Dashboard

**Analytics dashboard for Album 2 progression data using BigQuery and Streamlit**

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Quick Start](#quick-start)
3. [Dashboard Features](#dashboard-features)
4. [Setup & Configuration](#setup--configuration)
5. [Deployment](#deployment)

---

## Project Overview

This project provides an analytics dashboard for analyzing Album 2 progression data, including:

* **BigQuery table**: `yotam-395120.peerplay.album_2_dashboard`
* **Interactive Streamlit dashboard** with multiple views and filters
* **Sticker progression visualization** by % collection
* **Rarity progression visualization** by completion

### Key Features

* ✅ Sticker progression bar chart (% revenue and user count by collection group)
* ✅ Rarity progression bar chart (% revenue and user count by rarity group)
* ✅ Distribution filter for sticker progression view
* ✅ Rarity completion filter for rarity view
* ✅ Summary tables with detailed metrics
* ✅ Modern, responsive UI/UX

---

## Quick Start

### Prerequisites

* Python 3.8+
* Google Cloud SDK (`gcloud`)
* BigQuery access to `yotam-395120.peerplay` dataset

### Installation

1. **Navigate to project directory**:

```bash
cd Album_2
```

2. **Set up Python environment**:

```bash
pip install -r requirements.txt
```

3. **Authenticate with Google Cloud**:

```bash
gcloud auth application-default login
```

4. **Run the dashboard**:

```bash
streamlit run album_2_dashboard.py
```

Or use the shell script:

```bash
chmod +x run_dashboard.sh
./run_dashboard.sh
```

5. **Access dashboard**:
   * **Local**: http://localhost:8501

---

## Dashboard Features

### Views

#### 1. Sticker Collection Progression (Bar Chart)

* Shows album progression by % collection of stickers
* Displays % of revenue and count of users for each progression group
* Grouped bar chart comparing revenue and user distribution
* Summary table with detailed metrics

#### 2. Rarity Progression (Bar Chart)

* Shows progression by rarity completion
* Displays % of revenue and count of users for each rarity group
* Grouped bar chart comparing revenue and user distribution
* Summary table with detailed metrics

### Filters

* **Distribution**: Filter sticker progression view by distribution values
* **Rarity Completion**: Filter rarity view by rarity completion values

---

## Setup & Configuration

### BigQuery Configuration

* **Project ID**: `yotam-395120`
* **Dataset ID**: `peerplay`
* **Table ID**: `album_2_dashboard`
* **Full Table Path**: `yotam-395120.peerplay.album_2_dashboard`

### Authentication

1. **Application Default Credentials (ADC)** (for local development):

```bash
gcloud auth application-default login
```

2. **Service Account** (for Streamlit Cloud deployment):
   * Set `GOOGLE_APPLICATION_CREDENTIALS_JSON` in Streamlit Cloud secrets
   * Or provide credentials path via `GOOGLE_APPLICATION_CREDENTIALS` environment variable

### Environment Variables

* `GCP_PROJECT_ID`: Google Cloud Project ID (default: `yotam-395120`)
* `BQ_DATASET_ID`: BigQuery dataset name (default: `peerplay`)
* `TABLE_ID`: BigQuery table name (default: `album_2_dashboard`)
* `SKIP_AUTH`: Set to `true` to skip authentication (for local dev)

---

## Deployment

### Deploying to Streamlit Cloud

1. Push code to GitHub repository
2. Connect repository to Streamlit Cloud
3. Add secrets in Streamlit Cloud settings:

```toml
[GOOGLE_APPLICATION_CREDENTIALS_JSON]
type = "service_account"
project_id = "yotam-395120"
private_key_id = "YOUR_PRIVATE_KEY_ID"
private_key = """-----BEGIN PRIVATE KEY-----
YOUR_PRIVATE_KEY_HERE
-----END PRIVATE KEY-----"""
client_email = "YOUR_SERVICE_ACCOUNT_EMAIL@yotam-395120.iam.gserviceaccount.com"
client_id = "YOUR_CLIENT_ID"
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "YOUR_CERT_URL"
```

4. Optional OAuth configuration:

```toml
GOOGLE_OAUTH_CLIENT_ID = "your-client-id.apps.googleusercontent.com"
GOOGLE_OAUTH_CLIENT_SECRET = "your-client-secret"
STREAMLIT_REDIRECT_URI = "https://your-app-url.streamlit.app/"
```

### Table Schema Requirements

The dashboard expects the following columns in the `album_2_dashboard` table:

**For Sticker Progression:**
* `sticker_progression` or `progression` or `collection_pct`: Progression group identifier
* `distribution`: Distribution category (for filtering)
* `revenue` or `total_revenue`: Revenue amount
* `users` or `user_count` or `count`: Number of users

**For Rarity Progression:**
* `rarity_progression` or `rarity` or `rarity_completion`: Rarity group identifier
* `rarity_completion`: Rarity completion category (for filtering)
* `revenue` or `total_revenue`: Revenue amount
* `users` or `user_count` or `count`: Number of users

---

## Troubleshooting

### Dashboard Issues

* **No data showing**: Check BigQuery authentication (`gcloud auth application-default login`)
* **Missing dependencies**: Install requirements (`pip install -r requirements.txt`)
* **Column not found**: Check that your BigQuery table has the expected column names

### BigQuery Issues

* **Permission errors**: Ensure service account has BigQuery access
* **Table not found**: Verify table exists and path is correct

---

## Project Structure

```
Album_2/
├── album_2_dashboard.py    # Main Streamlit dashboard
├── requirements.txt        # Python dependencies
├── run_dashboard.sh        # Shell script to run dashboard
├── .gitignore             # Git ignore file
└── README.md              # This file
```

---

**Last Updated**: December 2024

**Project Version**: 1.0
