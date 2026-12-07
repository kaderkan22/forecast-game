from os import environ

SESSION_CONFIGS = [
    dict(
        name='clul_baseline',
        display_name="CLUL Baseline (no AI, no disruption)",
        num_demo_participants=2,
        app_sequence=['forecast_game'],
        ai_enabled=False,
        disruption_size=0,
        disruption_rounds='',
        demand_seed=42,
    ),
    dict(
        name='clul_ai',
        display_name="CLUL + AI (no disruption)",
        num_demo_participants=2,
        app_sequence=['forecast_game'],
        ai_enabled=True,
        disruption_size=0,
        disruption_rounds='',
        demand_seed=42,
    ),
    dict(
        name='clul_disruption',
        display_name="CLUL + Disruption (no AI)",
        num_demo_participants=2,
        app_sequence=['forecast_game'],
        ai_enabled=False,
        disruption_size=150,
        disruption_rounds='5,6,7',
        demand_seed=42,
    ),
    dict(
        name='clul_ai_disruption',
        display_name="CLUL + AI + Disruption",
        num_demo_participants=2,
        app_sequence=['forecast_game'],
        ai_enabled=True,
        disruption_size=150,
        disruption_rounds='5,6,7',
        demand_seed=42,
    ),
]

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1.00,
    participation_fee=0.00,
    doc="",
)

PARTICIPANT_FIELDS = []
SESSION_FIELDS = []

LANGUAGE_CODE = 'en'
REAL_WORLD_CURRENCY_CODE = 'USD'
USE_POINTS = True

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD')

DEMO_PAGE_INTRO_HTML = """
Forecast Sharing Game - Ozer, Zheng & Chen (2011) CLUL replication
"""

SECRET_KEY = '9924253167382'

ROOMS = [
    dict(
        name='scr_class',
        display_name='SCR Classroom Trial (8 Dec)',
    ),
]