"""
Configuration file for Multi-Agent ROI Optimization Ecosystem
"""

import os
from typing import Dict, Optional

class Config:
    """Configuration class for the application."""
    
    # API Keys (set these as environment variables)
    ALPHA_VANTAGE_API_KEY: Optional[str] = os.getenv('ALPHA_VANTAGE_API_KEY')
    FRED_API_KEY: Optional[str] = os.getenv('FRED_API_KEY')
    NEWSAPI_KEY: Optional[str] = os.getenv('NEWSAPI_KEY')
    
    # Financial Data Settings
    DEFAULT_SYMBOLS: list = [
        'AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 
        'SPY', 'QQQ', 'NVDA', 'META', 'NFLX'
    ]
    
    # News Settings
    NEWS_QUERY: str = "finance OR markets OR stocks OR economy"
    MAX_NEWS_ARTICLES: int = 15
    
    # Economic Indicators
    FRED_SERIES: Dict[str, str] = {
        'GDP': 'GDP',
        'UNRATE': 'UNRATE',  # Unemployment Rate
        'CPIAUCSL': 'CPIAUCSL',  # Consumer Price Index
        'FEDFUNDS': 'FEDFUNDS',  # Federal Funds Rate
        'DGS10': 'DGS10',  # 10-Year Treasury Rate
        'DEXUSEU': 'DEXUSEU',  # US/Euro Exchange Rate
    }
    
    # Web App Settings
    FLASK_DEBUG: bool = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    FLASK_HOST: str = os.getenv('FLASK_HOST', '0.0.0.0')
    FLASK_PORT: int = int(os.getenv('FLASK_PORT', '5000'))
    
    # Data Refresh Settings
    MARKET_DATA_REFRESH_INTERVAL: int = 300  # 5 minutes
    NEWS_REFRESH_INTERVAL: int = 600  # 10 minutes
    
    # Output Settings
    OUTPUT_DIR: str = os.getenv('OUTPUT_DIR', 'output')
    
    @classmethod
    def get_api_keys(cls) -> Dict[str, str]:
        """Get all API keys as a dictionary."""
        return {
            'alpha_vantage': cls.ALPHA_VANTAGE_API_KEY,
            'fred': cls.FRED_API_KEY,
            'newsapi': cls.NEWSAPI_KEY,
        }
    
    @classmethod
    def validate_api_keys(cls) -> Dict[str, bool]:
        """Validate which API keys are available."""
        return {
            'alpha_vantage': bool(cls.ALPHA_VANTAGE_API_KEY),
            'fred': bool(cls.FRED_API_KEY),
            'newsapi': bool(cls.NEWSAPI_KEY),
        }
    
    @classmethod
    def get_missing_api_keys(cls) -> list:
        """Get list of missing API keys."""
        missing = []
        if not cls.ALPHA_VANTAGE_API_KEY:
            missing.append('ALPHA_VANTAGE_API_KEY')
        if not cls.FRED_API_KEY:
            missing.append('FRED_API_KEY')
        if not cls.NEWSAPI_KEY:
            missing.append('NEWSAPI_KEY')
        return missing

# Environment variable documentation
ENV_VARS_DOC = """
Environment Variables:

ALPHA_VANTAGE_API_KEY: Free API key from https://www.alphavantage.co/
FRED_API_KEY: Free API key from https://fred.stlouisfed.org/docs/api/api_key.html
NEWSAPI_KEY: Free API key from https://newsapi.org/
FLASK_DEBUG: Set to 'False' for production
FLASK_HOST: Host to bind Flask app (default: 0.0.0.0)
FLASK_PORT: Port to bind Flask app (default: 5000)
OUTPUT_DIR: Directory for output files (default: output)

Example .env file:
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
FRED_API_KEY=your_fred_key_here
NEWSAPI_KEY=your_newsapi_key_here
FLASK_DEBUG=True
"""
