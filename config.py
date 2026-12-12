import os

class Config:
    """Base configuration class."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-secret-key')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Valid service cities
    CITIES = ['Patna', 'Noida']
    
    # Building categories and base inspection fees
    BUILDING_CATEGORIES = {
        'Apartment': {'fee': 500.0},
        'Villa': {'fee': 1000.0},
        'Commercial Space': {'fee': 2000.0}
    }
    
    # Default health card value config
    HEALTH_CARD_BASE_VALUE = 100.0

class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///homekaro_dev.db'

class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

# Mapping of configuration names to objects
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config(config_name: str = 'default') -> type:
    """
    Retrieves the configuration class based on the provided name.

    :param config_name: The name of the configuration ('development', 'production', 'default').
    :return: The matching configuration class.
    """
    return config_map.get(config_name, DevelopmentConfig)