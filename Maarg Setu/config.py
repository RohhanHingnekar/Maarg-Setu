import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'maargsetu-transit-secret-key-2026-ludhiana')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, 'maargsetu.db'))
    
    # City Defaults
    CITY_NAME = "Ludhiana"
    STATE_NAME = "Punjab"
    COUNTRY_NAME = "India"
    MAP_CENTER = [30.9010, 75.8450]  # Lat, Lon
    MAP_DEFAULT_ZOOM = 13
    
    # Demo disclaimer banner
    IS_DEMO_DATA = True
    DEMO_DISCLAIMER = "Notice: All transit routes, bus stop positions, and schedules are demonstration sample data designed for Ludhiana city prototyping."
