import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from projects.models import MasterData

masters = [
    ('DIVISION', 'Division A'),
    ('DIVISION', 'Division B'),
    ('ZONE', 'Zone North'),
    ('ZONE', 'Zone South'),
    ('SUB_DIVISION', 'Sub-Division 1'),
    ('SUB_DIVISION', 'Sub-Division 2'),
    ('CIRCLE', 'Circle X'),
    ('CIRCLE', 'Circle Y'),
    ('DISTRICT', 'District 1'),
    ('DISTRICT', 'District 2'),
    ('TOWN', 'Town Alpha'),
    ('TOWN', 'Town Beta'),
    ('SCHEME', 'Scheme 101'),
    ('SCHEME', 'Scheme 102'),
    ('SCHEME_TYPE', 'Type A'),
    ('SCHEME_TYPE', 'Type B'),
    ('WORK_TYPE', 'Construction'),
    ('WORK_TYPE', 'Maintenance'),
    ('PROJECT_CATEGORY', 'Infrastructure'),
    ('PROJECT_CATEGORY', 'Energy'),
    ('BANK', 'State Bank'),
    ('BANK', 'HDFC Bank'),
    ('CONTRACTOR', 'Contractor X'),
    ('CONTRACTOR', 'Contractor Y'),
    ('ETP', 'ETP Standard'),
]

for m_type, m_name in masters:
    MasterData.objects.get_or_create(type=m_type, name=m_name)

print(f"Loaded {len(masters)} master data records.")
