#!/usr/bin/env python3
"""
Album 2 Dashboard
Connects to BigQuery album_2_dashboard table and displays album progression analytics
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from google.cloud import bigquery
from google.auth import default
from google.oauth2 import service_account
from google_auth_oauthlib.flow import Flow
import json
from datetime import datetime, timedelta
import os
import streamlit.components.v1 as components

# Page configuration
st.set_page_config(
    page_title="Album 2 Dashboard",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM CSS FOR MODERN UI/UX
# ============================================================================

def inject_custom_css():
    """Inject custom CSS for modern UI/UX"""
    st.markdown("""
    <style>
        /* Main theme colors */
        :root {
            --primary-color: #1f77b4;
            --secondary-color: #ff7f0e;
            --success-color: #2ca02c;
            --danger-color: #d62728;
            --bg-color: #f8f9fa;
            --card-bg: #ffffff;
            --text-primary: #1e1e1e;
            --text-secondary: #6c757d;
            --border-color: #dee2e6;
        }
        
        /* Main container styling */
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        
        /* Header styling */
        h1 {
            color: #1e1e1e;
            font-weight: 700;
            margin-bottom: 0.5rem;
        }
        
        h2 {
            color: #1e1e1e;
            font-weight: 600;
            margin-top: 1.5rem;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #e9ecef;
        }
        
        h3 {
            color: #1e1e1e;
            font-weight: 600;
            margin-top: 1.25rem;
            margin-bottom: 0.75rem;
        }
        
        /* Sidebar styling */
        .css-1d391kg {
            background-color: #ffffff;
        }
        
        [data-testid="stSidebar"] {
            background-color: #f8f9fa;
            border-right: 1px solid #dee2e6;
        }
        
        [data-testid="stSidebar"] .css-1d391kg {
            background-color: #f8f9fa;
        }
        
        /* Card-like containers */
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 10px;
            color: white;
            margin-bottom: 1rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        /* Button styling */
        .stButton > button {
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1.5rem;
            font-weight: 500;
            transition: all 0.3s ease;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
        }
        
        /* Selectbox and multiselect styling */
        .stSelectbox > div > div {
            border-radius: 8px;
        }
        
        .stMultiSelect > div > div {
            border-radius: 8px;
        }
        
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #f8f9fa;
            padding: 0.5rem;
            border-radius: 10px;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 0.75rem 1.5rem;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stTabs [aria-selected="true"] {
            background-color: #667eea;
            color: white;
        }
        
        /* Dataframe styling */
        .dataframe {
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        /* Info boxes */
        .stInfo {
            border-radius: 8px;
            border-left: 4px solid #17a2b8;
        }
        
        .stWarning {
            border-radius: 8px;
            border-left: 4px solid #ffc107;
        }
        
        .stSuccess {
            border-radius: 8px;
            border-left: 4px solid #28a745;
        }
        
        /* Metric containers */
        [data-testid="stMetricValue"] {
            font-size: 1.5rem;
            font-weight: 600;
        }
        
        [data-testid="stMetricLabel"] {
            font-size: 0.9rem;
            color: #6c757d;
        }
        
        /* Spacing improvements */
        .element-container {
            margin-bottom: 1.5rem;
        }
        
        /* Status indicators */
        .status-green {
            color: #28a745;
            font-size: 1.2rem;
        }
        
        .status-red {
            color: #dc3545;
            font-size: 1.2rem;
        }
        
        .status-neutral {
            color: #6c757d;
            font-size: 1.2rem;
        }
        
        /* Divider styling */
        hr {
            margin: 2rem 0;
            border: none;
            border-top: 2px solid #e9ecef;
        }
        
        /* Sidebar section headers */
        [data-testid="stSidebar"] h3 {
            color: #495057;
            font-size: 1rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-top: 0.75rem;
            margin-bottom: 0.5rem;
        }
        
        /* Reduce spacing in sidebar */
        [data-testid="stSidebar"] .element-container {
            margin-bottom: 0.75rem;
        }
        
        [data-testid="stSidebar"] .stMarkdown {
            margin-bottom: 0.5rem;
        }
        
        [data-testid="stSidebar"] hr {
            margin: 0.75rem 0;
        }
        
        /* Filter section styling */
        .filter-section {
            background-color: #ffffff;
            padding: 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            border: 1px solid #dee2e6;
        }
        
        /* Plotly chart container */
        .js-plotly-plot {
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        /* Loading spinner */
        .stSpinner > div {
            border-color: #667eea;
        }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# GOOGLE OAUTH AUTHENTICATION
# ============================================================================

# Allowed email domains (Peerplay employees)
ALLOWED_DOMAINS = ['peerplay.com', 'peerplay.io']
ALLOWED_EMAILS = []

def check_authorization(email):
    """Check if user's email is authorized"""
    if not email:
        return False
    
    if ALLOWED_EMAILS and email.lower() in [e.lower() for e in ALLOWED_EMAILS]:
        return True
    
    email_domain = email.split('@')[-1].lower() if '@' in email else ''
    return email_domain in [d.lower() for d in ALLOWED_DOMAINS]

def get_google_oauth_url():
    """Get Google OAuth URL for authentication"""
    client_id = None
    client_secret = None
    
    if hasattr(st, 'secrets'):
        try:
            if 'GOOGLE_OAUTH_CLIENT_ID' in st.secrets:
                client_id = st.secrets['GOOGLE_OAUTH_CLIENT_ID']
            elif hasattr(st.secrets, 'get'):
                client_id = st.secrets.get('GOOGLE_OAUTH_CLIENT_ID')
            if not client_id and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                try:
                    if hasattr(creds_json, 'get'):
                        client_id = creds_json.get('GOOGLE_OAUTH_CLIENT_ID')
                    elif hasattr(creds_json, '__getitem__'):
                        if 'GOOGLE_OAUTH_CLIENT_ID' in creds_json:
                            client_id = creds_json['GOOGLE_OAUTH_CLIENT_ID']
                except:
                    pass
        except (KeyError, AttributeError, TypeError):
            pass
        
        try:
            if 'GOOGLE_OAUTH_CLIENT_SECRET' in st.secrets:
                client_secret = st.secrets['GOOGLE_OAUTH_CLIENT_SECRET']
            elif hasattr(st.secrets, 'get'):
                client_secret = st.secrets.get('GOOGLE_OAUTH_CLIENT_SECRET')
            if not client_secret and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                try:
                    if hasattr(creds_json, 'get'):
                        client_secret = creds_json.get('GOOGLE_OAUTH_CLIENT_SECRET')
                    elif hasattr(creds_json, '__getitem__'):
                        if 'GOOGLE_OAUTH_CLIENT_SECRET' in creds_json:
                            client_secret = creds_json['GOOGLE_OAUTH_CLIENT_SECRET']
                except:
                    pass
        except (KeyError, AttributeError, TypeError):
            pass
    
    if not client_id:
        client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
    if not client_secret:
        client_secret = os.environ.get('GOOGLE_OAUTH_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        return None
    
    redirect_uri = None
    if hasattr(st, 'secrets'):
        try:
            if 'STREAMLIT_REDIRECT_URI' in st.secrets:
                redirect_uri = st.secrets['STREAMLIT_REDIRECT_URI']
            elif hasattr(st.secrets, 'get'):
                redirect_uri = st.secrets.get('STREAMLIT_REDIRECT_URI')
            if not redirect_uri and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                try:
                    if hasattr(creds_json, 'get'):
                        redirect_uri = creds_json.get('STREAMLIT_REDIRECT_URI')
                    elif hasattr(creds_json, '__getitem__'):
                        if 'STREAMLIT_REDIRECT_URI' in creds_json:
                            redirect_uri = creds_json['STREAMLIT_REDIRECT_URI']
                except:
                    pass
        except (KeyError, AttributeError, TypeError):
            pass
    
    if not redirect_uri:
        redirect_uri = os.environ.get('STREAMLIT_REDIRECT_URI')
    
    if not redirect_uri:
        try:
            if hasattr(st, 'server'):
                redirect_uri = f"https://{st.server.serverAddress}/"
            else:
                redirect_uri = "https://album-2-dashboard.streamlit.app/"
        except:
            redirect_uri = "https://album-2-dashboard.streamlit.app/"
    
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": client_id,
                "client_secret": client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [redirect_uri]
            }
        },
        scopes=["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/userinfo.profile"],
        redirect_uri=redirect_uri
    )
    
    authorization_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='false',
        prompt='consent'
    )
    
    return authorization_url

def is_oauth_configured():
    """Check if OAuth credentials are configured"""
    client_id = None
    client_secret = None
    
    if hasattr(st, 'secrets'):
        try:
            if 'GOOGLE_OAUTH_CLIENT_ID' in st.secrets:
                client_id = st.secrets['GOOGLE_OAUTH_CLIENT_ID']
            elif hasattr(st.secrets, 'get'):
                client_id = st.secrets.get('GOOGLE_OAUTH_CLIENT_ID')
            if not client_id and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                try:
                    if hasattr(creds_json, 'get'):
                        client_id = creds_json.get('GOOGLE_OAUTH_CLIENT_ID')
                    elif hasattr(creds_json, '__getitem__'):
                        if 'GOOGLE_OAUTH_CLIENT_ID' in creds_json:
                            client_id = creds_json['GOOGLE_OAUTH_CLIENT_ID']
                except:
                    pass
        except (KeyError, AttributeError, TypeError):
            pass
        
        try:
            if 'GOOGLE_OAUTH_CLIENT_SECRET' in st.secrets:
                client_secret = st.secrets['GOOGLE_OAUTH_CLIENT_SECRET']
            elif hasattr(st.secrets, 'get'):
                client_secret = st.secrets.get('GOOGLE_OAUTH_CLIENT_SECRET')
            if not client_secret and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                try:
                    if hasattr(creds_json, 'get'):
                        client_secret = creds_json.get('GOOGLE_OAUTH_CLIENT_SECRET')
                    elif hasattr(creds_json, '__getitem__'):
                        if 'GOOGLE_OAUTH_CLIENT_SECRET' in creds_json:
                            client_secret = creds_json['GOOGLE_OAUTH_CLIENT_SECRET']
                except:
                    pass
        except (KeyError, AttributeError, TypeError):
            pass
    
    if not client_id:
        client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
    if not client_secret:
        client_secret = os.environ.get('GOOGLE_OAUTH_CLIENT_SECRET')
    
    return client_id is not None and client_secret is not None

def authenticate_user():
    """Authenticate user with Google OAuth (optional)"""
    if not is_oauth_configured():
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = True
            st.session_state.user_email = "public-user@streamlit.app"
            st.session_state.user_name = "Public User"
        return st.session_state.user_email
    
    if 'authenticated' in st.session_state and st.session_state.authenticated:
        if 'user_email' in st.session_state:
            return st.session_state.user_email
        return True
    
    query_params = st.query_params
    code = query_params.get('code')
    
    if code:
        try:
            client_id = None
            client_secret = None
            
            if hasattr(st, 'secrets'):
                try:
                    if 'GOOGLE_OAUTH_CLIENT_ID' in st.secrets:
                        client_id = st.secrets['GOOGLE_OAUTH_CLIENT_ID']
                    elif hasattr(st.secrets, 'get'):
                        client_id = st.secrets.get('GOOGLE_OAUTH_CLIENT_ID')
                    if not client_id and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                        creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                        try:
                            if hasattr(creds_json, 'get'):
                                client_id = creds_json.get('GOOGLE_OAUTH_CLIENT_ID')
                            elif hasattr(creds_json, '__getitem__'):
                                if 'GOOGLE_OAUTH_CLIENT_ID' in creds_json:
                                    client_id = creds_json['GOOGLE_OAUTH_CLIENT_ID']
                        except:
                            pass
                except:
                    pass
                
                try:
                    if 'GOOGLE_OAUTH_CLIENT_SECRET' in st.secrets:
                        client_secret = st.secrets['GOOGLE_OAUTH_CLIENT_SECRET']
                    elif hasattr(st.secrets, 'get'):
                        client_secret = st.secrets.get('GOOGLE_OAUTH_CLIENT_SECRET')
                    if not client_secret and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                        creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                        try:
                            if hasattr(creds_json, 'get'):
                                client_secret = creds_json.get('GOOGLE_OAUTH_CLIENT_SECRET')
                            elif hasattr(creds_json, '__getitem__'):
                                if 'GOOGLE_OAUTH_CLIENT_SECRET' in creds_json:
                                    client_secret = creds_json['GOOGLE_OAUTH_CLIENT_SECRET']
                        except:
                            pass
                except:
                    pass
            
            if not client_id:
                client_id = os.environ.get('GOOGLE_OAUTH_CLIENT_ID')
            if not client_secret:
                client_secret = os.environ.get('GOOGLE_OAUTH_CLIENT_SECRET')
            
            if not client_id or not client_secret:
                st.error("OAuth configuration missing. Please contact administrator.")
                return None
            
            redirect_uri = None
            if hasattr(st, 'secrets'):
                try:
                    if 'STREAMLIT_REDIRECT_URI' in st.secrets:
                        redirect_uri = st.secrets['STREAMLIT_REDIRECT_URI']
                    elif hasattr(st.secrets, 'get'):
                        redirect_uri = st.secrets.get('STREAMLIT_REDIRECT_URI')
                    if not redirect_uri and 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                        creds_json = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                        try:
                            if hasattr(creds_json, 'get'):
                                redirect_uri = creds_json.get('STREAMLIT_REDIRECT_URI')
                            elif hasattr(creds_json, '__getitem__'):
                                if 'STREAMLIT_REDIRECT_URI' in creds_json:
                                    redirect_uri = creds_json['STREAMLIT_REDIRECT_URI']
                        except:
                            pass
                except (KeyError, AttributeError, TypeError):
                    pass
            
            if not redirect_uri:
                redirect_uri = os.environ.get('STREAMLIT_REDIRECT_URI')
            
            if not redirect_uri:
                try:
                    if hasattr(st, 'server'):
                        redirect_uri = f"https://{st.server.serverAddress}/"
                    else:
                        redirect_uri = "https://album-2-dashboard.streamlit.app/"
                except:
                    redirect_uri = "https://album-2-dashboard.streamlit.app/"
            
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [redirect_uri]
                    }
                },
                scopes=["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/userinfo.profile"],
                redirect_uri=redirect_uri
            )
            
            flow.fetch_token(code=code)
            credentials = flow.credentials
            
            import requests
            
            user_info_response = requests.get(
                'https://www.googleapis.com/oauth2/v2/userinfo',
                headers={'Authorization': f'Bearer {credentials.token}'}
            )
            user_info = user_info_response.json()
            user_email = user_info.get('email', '')
            
            if check_authorization(user_email):
                st.session_state.authenticated = True
                st.session_state.user_email = user_email
                st.session_state.user_name = user_info.get('name', '')
                st.query_params.clear()
                st.rerun()
                return user_email
            else:
                st.error(f"❌ Access Denied: {user_email} is not authorized to access this dashboard.")
                st.info("This dashboard is restricted to Peerplay employees only.")
                return None
                
        except Exception as e:
            st.error(f"Authentication error: {e}")
            return None
    
    if is_oauth_configured():
        st.title("🔐 Authentication Required")
        st.markdown("Please sign in with your Google account to access the Album 2 Dashboard.")
        
        auth_url = get_google_oauth_url()
        if auth_url:
            st.markdown(f"[**Click here to sign in with Google**]({auth_url})")
        else:
            st.error("OAuth configuration error. Please check your OAuth credentials.")
        
        st.stop()
        return None
    else:
        st.title("🔐 Authentication Setup Required")
        st.warning("OAuth credentials are not configured. The dashboard will work without authentication, but it's recommended to set up OAuth for security.")
        
        if st.button("Continue Without Authentication (Not Recommended)"):
            if 'authenticated' not in st.session_state:
                st.session_state.authenticated = True
                st.session_state.user_email = "public-user@streamlit.app"
                st.session_state.user_name = "Public User"
            st.rerun()
        
        st.stop()
        return None

# Authenticate user before showing dashboard
SKIP_AUTH = os.environ.get('SKIP_AUTH', 'false').lower() == 'true'
if not SKIP_AUTH:
    user_email = authenticate_user()
    if not user_email:
        st.stop()
else:
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = True
        st.session_state.user_email = "local-dev@peerplay.com"
        st.session_state.user_name = "Local Developer"

# Configuration
PROJECT_ID = os.environ.get('GCP_PROJECT_ID', 'yotam-395120')
DATASET_ID = os.environ.get('BQ_DATASET_ID', 'peerplay')
TABLE_ID = os.environ.get('TABLE_ID', 'album_2_dashboard')
FULL_TABLE = f'{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}'

# Initialize BigQuery client
@st.cache_resource
def get_bigquery_client():
    """Initialize and return BigQuery client with multiple authentication methods"""
    try:
        # Method 1: Service account JSON from Streamlit Cloud secrets
        try:
            if hasattr(st, 'secrets'):
                if 'GOOGLE_APPLICATION_CREDENTIALS_JSON' in st.secrets:
                    secret_value = st.secrets['GOOGLE_APPLICATION_CREDENTIALS_JSON']
                    if isinstance(secret_value, dict):
                        creds_dict = secret_value
                        credentials = service_account.Credentials.from_service_account_info(
                            creds_dict,
                            scopes=["https://www.googleapis.com/auth/cloud-platform"]
                        )
                        client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
                        return client
                    else:
                        service_account_data = secret_value
                        if isinstance(service_account_data, str):
                            try:
                                creds_dict = json.loads(service_account_data)
                            except (json.JSONDecodeError, ValueError):
                                cleaned = service_account_data.strip()
                                if cleaned.startswith('"') and cleaned.endswith('"'):
                                    cleaned = cleaned[1:-1]
                                elif cleaned.startswith("'") and cleaned.endswith("'"):
                                    cleaned = cleaned[1:-1]
                                cleaned = cleaned.replace('\\"', '"')
                                cleaned = cleaned.replace("\\'", "'")
                                try:
                                    creds_dict = json.loads(cleaned)
                                except (json.JSONDecodeError, ValueError):
                                    cleaned = cleaned.replace('\\n', '\n')
                                    creds_dict = json.loads(cleaned)
                        else:
                            creds_dict = dict(service_account_data)
                        
                        credentials = service_account.Credentials.from_service_account_info(
                            creds_dict,
                            scopes=["https://www.googleapis.com/auth/cloud-platform"]
                        )
                        client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
                        return client
        except Exception:
            pass
        
        # Method 2: Environment variable with JSON string
        creds_json_str = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS_JSON')
        if creds_json_str:
            try:
                creds_dict = json.loads(creds_json_str)
                credentials = service_account.Credentials.from_service_account_info(
                    creds_dict,
                    scopes=["https://www.googleapis.com/auth/cloud-platform"]
                )
                client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
                return client
            except Exception:
                pass
        
        # Method 3: Service account file path
        creds_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
        if creds_path and os.path.exists(creds_path):
            credentials = service_account.Credentials.from_service_account_file(
                creds_path,
                scopes=["https://www.googleapis.com/auth/cloud-platform"]
            )
            client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
            return client
        
        # Method 4: Application Default Credentials (for local development)
        try:
            credentials, project = default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
            client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
            return client
        except Exception:
            st.error("❌ Failed to initialize BigQuery client")
            st.error("**Authentication Error:** No valid credentials found.")
            st.markdown("""
            **For Streamlit Cloud deployment:**
            1. Go to your app settings in Streamlit Cloud
            2. Click "Secrets" tab
            3. Add secret named: GOOGLE_APPLICATION_CREDENTIALS_JSON
            4. Paste your service account JSON in TOML format with triple quotes
            5. Save and redeploy the app
            
            **For local development:**
            Run: gcloud auth application-default login
            """)
            return None
            
    except Exception as e:
        st.error(f"❌ Failed to initialize BigQuery client: {e}")
        return None


@st.cache_data(ttl=60)
def load_data(_client, distribution_filter=None):
    """Load data from BigQuery for sticker progression view"""
    try:
        query = f"""
        SELECT *
        FROM `{FULL_TABLE}`
        WHERE 1=1
        """
        
        if distribution_filter and len(distribution_filter) > 0:
            dist_list = ','.join([f"'{d}'" for d in distribution_filter])
            query += f" AND distribution IN ({dist_list})"
        
        df = _client.query(query).to_dataframe()
        return df
        
    except Exception as e:
        st.error(f"Error loading data: {e}")
        import traceback
        st.error(f"Traceback: {traceback.format_exc()}")
        return pd.DataFrame()


@st.cache_data(ttl=60)
def load_rarity_data(_client, rarity_completion_filter=None):
    """Load data from BigQuery for rarity progression view"""
    try:
        query = f"""
        SELECT *
        FROM `{FULL_TABLE}`
        WHERE 1=1
        """
        
        if rarity_completion_filter and len(rarity_completion_filter) > 0:
            rarity_list = ','.join([f"'{r}'" for r in rarity_completion_filter])
            query += f" AND rarity_completion IN ({rarity_list})"
        
        df = _client.query(query).to_dataframe()
        return df
        
    except Exception as e:
        st.error(f"Error loading rarity data: {e}")
        import traceback
        st.error(f"Traceback: {traceback.format_exc()}")
        return pd.DataFrame()


def get_filter_options(df):
    """Get unique values for filters"""
    options = {
        'distribution': sorted(df['distribution'].dropna().unique().tolist()) if len(df) > 0 and 'distribution' in df.columns else [],
        'rarity_completion': sorted(df['rarity_completion'].dropna().unique().tolist()) if len(df) > 0 and 'rarity_completion' in df.columns else [],
    }
    return options


def create_sticker_progression_chart(df):
    """Create bar chart for sticker progression by % collection"""
    if len(df) == 0:
        return None
    
    # Check for required columns - try different possible column names
    progression_col = None
    for col_name in ['sticker_progression', 'progression', 'collection_pct', 'collection_percentage', 'sticker_pct']:
        if col_name in df.columns:
            progression_col = col_name
            break
    
    if progression_col is None:
        st.warning(f"Sticker progression column not found. Available columns: {list(df.columns)}")
        return None
    
    # Find revenue and user count columns
    revenue_col = None
    for col_name in ['revenue', 'total_revenue', 'revenue_pct', 'pct_revenue', 'revenue_percentage']:
        if col_name in df.columns:
            revenue_col = col_name
            break
    
    users_col = None
    for col_name in ['users', 'user_count', 'count', 'num_users', 'dau']:
        if col_name in df.columns:
            users_col = col_name
            break
    
    if revenue_col is None or users_col is None:
        st.warning(f"Required columns not found. Available: {list(df.columns)}. Need revenue and user count columns.")
        return None
    
    # Aggregate data by progression group
    agg_df = df.groupby(progression_col).agg({
        revenue_col: 'sum',
        users_col: 'sum'
    }).reset_index()
    
    # Calculate percentages
    total_revenue = agg_df[revenue_col].sum()
    total_users = agg_df[users_col].sum()
    
    agg_df['revenue_pct'] = (agg_df[revenue_col] / total_revenue * 100) if total_revenue > 0 else 0
    agg_df['users_pct'] = (agg_df[users_col] / total_users * 100) if total_users > 0 else 0
    
    # Sort by progression group
    agg_df = agg_df.sort_values(progression_col)
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='% Revenue',
        x=agg_df[progression_col],
        y=agg_df['revenue_pct'],
        marker_color='#667eea',
        text=agg_df['revenue_pct'].apply(lambda x: f'{x:.1f}%'),
        textposition='outside'
    ))
    
    fig.add_trace(go.Bar(
        name='% Users',
        x=agg_df[progression_col],
        y=agg_df['users_pct'],
        marker_color='#764ba2',
        text=agg_df['users_pct'].apply(lambda x: f'{x:.1f}%'),
        textposition='outside'
    ))
    
    fig.update_layout(
        title='Sticker Collection Progression - % Revenue & % Users by Group',
        xaxis_title='Collection Progress (%)',
        yaxis_title='Percentage (%)',
        barmode='group',
        legend=dict(yanchor="top", y=0.99, xanchor="right", x=0.99),
        hovermode='x unified',
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
    
    return fig


def create_rarity_progression_chart(df):
    """Create bar chart for rarity progression"""
    if len(df) == 0:
        return None
    
    # Check for required columns - try different possible column names
    rarity_col = None
    for col_name in ['rarity_progression', 'rarity', 'rarity_completion', 'rarity_level', 'rarity_pct']:
        if col_name in df.columns:
            rarity_col = col_name
            break
    
    if rarity_col is None:
        st.warning(f"Rarity progression column not found. Available columns: {list(df.columns)}")
        return None
    
    # Find revenue and user count columns
    revenue_col = None
    for col_name in ['revenue', 'total_revenue', 'revenue_pct', 'pct_revenue', 'revenue_percentage']:
        if col_name in df.columns:
            revenue_col = col_name
            break
    
    users_col = None
    for col_name in ['users', 'user_count', 'count', 'num_users', 'dau']:
        if col_name in df.columns:
            users_col = col_name
            break
    
    if revenue_col is None or users_col is None:
        st.warning(f"Required columns not found. Available: {list(df.columns)}. Need revenue and user count columns.")
        return None
    
    # Aggregate data by rarity group
    agg_df = df.groupby(rarity_col).agg({
        revenue_col: 'sum',
        users_col: 'sum'
    }).reset_index()
    
    # Calculate percentages
    total_revenue = agg_df[revenue_col].sum()
    total_users = agg_df[users_col].sum()
    
    agg_df['revenue_pct'] = (agg_df[revenue_col] / total_revenue * 100) if total_revenue > 0 else 0
    agg_df['users_pct'] = (agg_df[users_col] / total_users * 100) if total_users > 0 else 0
    
    # Sort by rarity group
    agg_df = agg_df.sort_values(rarity_col)
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='% Revenue',
        x=agg_df[rarity_col],
        y=agg_df['revenue_pct'],
        marker_color='#ff6b6b',
        text=agg_df['revenue_pct'].apply(lambda x: f'{x:.1f}%'),
        textposition='outside'
    ))
    
    fig.add_trace(go.Bar(
        name='% Users',
        x=agg_df[rarity_col],
        y=agg_df['users_pct'],
        marker_color='#4ecdc4',
        text=agg_df['users_pct'].apply(lambda x: f'{x:.1f}%'),
        textposition='outside'
    ))
    
    fig.update_layout(
        title='Rarity Progression - % Revenue & % Users by Group',
        xaxis_title='Rarity Completion',
        yaxis_title='Percentage (%)',
        barmode='group',
        legend=dict(yanchor="top", y=0.99, xanchor="right", x=0.99),
        hovermode='x unified',
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#f0f0f0')
    
    return fig


def create_summary_table(df, group_col):
    """Create summary table for progression data"""
    if len(df) == 0:
        return pd.DataFrame()
    
    # Find revenue and user count columns
    revenue_col = None
    for col_name in ['revenue', 'total_revenue', 'revenue_pct', 'pct_revenue']:
        if col_name in df.columns:
            revenue_col = col_name
            break
    
    users_col = None
    for col_name in ['users', 'user_count', 'count', 'num_users', 'dau']:
        if col_name in df.columns:
            users_col = col_name
            break
    
    if revenue_col is None or users_col is None or group_col not in df.columns:
        return pd.DataFrame()
    
    # Aggregate data
    agg_df = df.groupby(group_col).agg({
        revenue_col: 'sum',
        users_col: 'sum'
    }).reset_index()
    
    # Calculate percentages
    total_revenue = agg_df[revenue_col].sum()
    total_users = agg_df[users_col].sum()
    
    agg_df['Revenue %'] = (agg_df[revenue_col] / total_revenue * 100).round(2)
    agg_df['Users %'] = (agg_df[users_col] / total_users * 100).round(2)
    agg_df['Revenue'] = agg_df[revenue_col].apply(lambda x: f"${x:,.2f}")
    agg_df['Users'] = agg_df[users_col].apply(lambda x: f"{x:,}")
    
    # Rename and select columns
    agg_df = agg_df.rename(columns={group_col: 'Progression Group'})
    result = agg_df[['Progression Group', 'Users', 'Users %', 'Revenue', 'Revenue %']]
    
    return result.sort_values('Progression Group')


def main():
    """Main dashboard function"""
    # Inject custom CSS
    inject_custom_css()
    
    # Modern header with gradient
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; 
                border-radius: 15px; 
                margin-bottom: 2rem;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; font-weight: 700;">
            📚 Album 2 Dashboard
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 0.5rem 0 0 0; font-size: 1.1rem;">
            Analyze album progression and sticker collection analytics
        </p>
        <p style="color: rgba(255, 255, 255, 0.8); margin: 0.5rem 0 0 0; font-size: 0.9rem;">
            <strong>Data Source:</strong> {FULL_TABLE}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show user info in sidebar
    if 'user_email' in st.session_state:
        st.sidebar.markdown("### 👤 User")
        st.sidebar.markdown(f"**Email**: {st.session_state.user_email}")
        if 'user_name' in st.session_state:
            st.sidebar.markdown(f"**Name**: {st.session_state.user_name}")
        if st.sidebar.button("🚪 Sign Out"):
            for key in list(st.session_state.keys()):
                if key.startswith('authenticated') or key.startswith('user_'):
                    del st.session_state[key]
            st.rerun()
        st.sidebar.markdown("<br>", unsafe_allow_html=True)
    
    # Initialize BigQuery client
    client = get_bigquery_client()
    if client is None:
        st.stop()
        return
    
    # Refresh button
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("🔄 Refresh Now"):
            st.cache_data.clear()
            st.rerun()
    
    # Sidebar: Modern header
    st.sidebar.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 0.75rem; 
                border-radius: 10px; 
                margin-bottom: 0.75rem;
                text-align: center;">
        <h3 style="color: white; margin: 0; font-size: 1.1rem;">
            ⚙️ Dashboard Controls
        </h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Load initial data to get filter options
    with st.spinner("Loading data from BigQuery..."):
        initial_df = load_data(client)
    
    if len(initial_df) == 0:
        st.warning("No data found in the table. Please check your BigQuery connection and table.")
        st.stop()
        return
    
    # Get filter options
    filter_options = get_filter_options(initial_df)
    
    # Sidebar: Data summary
    st.sidebar.markdown("### 📊 Data Summary")
    st.sidebar.markdown(f"""
    <div style="background-color: #e7f3ff; 
                padding: 0.75rem; 
                border-radius: 8px; 
                border-left: 4px solid #1f77b4;
                margin-bottom: 0.5rem;">
        <p style="margin: 0; font-weight: 600; color: #1e1e1e; font-size: 0.9rem;">Total Rows</p>
        <p style="margin: 0.25rem 0 0 0; font-size: 1.3rem; color: #1f77b4; font-weight: 700;">
            {len(initial_df):,}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown("<hr style='margin: 0.75rem 0;'>", unsafe_allow_html=True)
    
    # Create tabs for different views
    tab1, tab2 = st.tabs(["📊 Sticker Progression", "🎨 Rarity Progression"])
    
    # Tab 1: Sticker Progression
    with tab1:
        # Modern section header
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    margin-bottom: 2rem;
                    border-left: 5px solid #667eea;">
            <h2 style="margin: 0; color: #1e1e1e; font-size: 1.5rem;">
                📊 Sticker Collection Progression
            </h2>
            <p style="margin: 0.5rem 0 0 0; color: #6c757d;">
                Album progression by % collection of stickers - showing % of revenue and count of users per group
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Filter for sticker progression
        st.markdown("### 🔍 Filter")
        
        if filter_options['distribution']:
            selected_distribution = st.multiselect(
                "Select Distribution",
                options=filter_options['distribution'],
                default=filter_options['distribution'],
                key="sticker_distribution_filter"
            )
        else:
            selected_distribution = []
            st.info("No distribution data available for filtering")
        
        # Load filtered data
        with st.spinner("Loading filtered data..."):
            sticker_df = load_data(client, distribution_filter=selected_distribution if selected_distribution else None)
        
        if len(sticker_df) > 0:
            # Create and display chart
            fig = create_sticker_progression_chart(sticker_df)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # Display summary table
            st.markdown("### 📋 Summary Table")
            
            # Find the progression column
            progression_col = None
            for col_name in ['sticker_progression', 'progression', 'collection_pct', 'collection_percentage', 'sticker_pct']:
                if col_name in sticker_df.columns:
                    progression_col = col_name
                    break
            
            if progression_col:
                summary_table = create_summary_table(sticker_df, progression_col)
                if len(summary_table) > 0:
                    st.dataframe(summary_table, use_container_width=True, hide_index=True)
        else:
            st.info("No data available for the selected filters")
    
    # Tab 2: Rarity Progression
    with tab2:
        # Modern section header
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    margin-bottom: 2rem;
                    border-left: 5px solid #ff6b6b;">
            <h2 style="margin: 0; color: #1e1e1e; font-size: 1.5rem;">
                🎨 Rarity Progression
            </h2>
            <p style="margin: 0.5rem 0 0 0; color: #6c757d;">
                Rarity progression analysis - showing % of revenue and count of users per rarity group
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Filter for rarity progression
        st.markdown("### 🔍 Filter")
        
        if filter_options['rarity_completion']:
            selected_rarity = st.multiselect(
                "Select Rarity Completion",
                options=filter_options['rarity_completion'],
                default=filter_options['rarity_completion'],
                key="rarity_completion_filter"
            )
        else:
            selected_rarity = []
            st.info("No rarity completion data available for filtering")
        
        # Load filtered data
        with st.spinner("Loading filtered data..."):
            rarity_df = load_rarity_data(client, rarity_completion_filter=selected_rarity if selected_rarity else None)
        
        if len(rarity_df) > 0:
            # Create and display chart
            fig = create_rarity_progression_chart(rarity_df)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # Display summary table
            st.markdown("### 📋 Summary Table")
            
            # Find the rarity column
            rarity_col = None
            for col_name in ['rarity_progression', 'rarity', 'rarity_completion', 'rarity_level', 'rarity_pct']:
                if col_name in rarity_df.columns:
                    rarity_col = col_name
                    break
            
            if rarity_col:
                summary_table = create_summary_table(rarity_df, rarity_col)
                if len(summary_table) > 0:
                    st.dataframe(summary_table, use_container_width=True, hide_index=True)
        else:
            st.info("No data available for the selected filters")
    
    # Footer
    st.markdown("---")
    st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.markdown(f"**Data Source:** `{FULL_TABLE}`")


if __name__ == '__main__':
    main()
