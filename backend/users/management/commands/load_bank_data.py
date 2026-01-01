import csv
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from users.models import BankBranch

class Command(BaseCommand):
    help = 'Load bank data from CSV file'

    def handle(self, *args, **kwargs):
        file_path = os.path.join(settings.BASE_DIR, 'data', 'IFSC.csv')
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        self.stdout.write(f'Loading data from {file_path}...')
        
        batch_size = 1000
        batch = []
        count = 0
        
        # Expected columns based on user description/standard datasets:
        # BANK,IFSC,BRANCH,CENTRE,DISTRICT,STATE,ADDRESS,CONTACT,IMPS,RTGS,CITY,ISO3166,NEFT,MICR,UPI
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Map CSV columns to model fields
                # Handle potential missing keys gracefully
                bank_branch = BankBranch(
                    ifsc=row.get('IFSC', '').strip(),
                    bank_name=row.get('BANK', '').strip(),
                    branch=row.get('BRANCH', '').strip(),
                    address=row.get('ADDRESS', '').strip(),
                    city=row.get('CITY', '').strip(),
                    district=row.get('DISTRICT', '').strip(),
                    state=row.get('STATE', '').strip(),
                )
                batch.append(bank_branch)
                
                if len(batch) >= batch_size:
                    BankBranch.objects.bulk_create(batch, ignore_conflicts=True)
                    count += len(batch)
                    self.stdout.write(f'Processed {count} records...')
                    batch = []
            
            if batch:
                BankBranch.objects.bulk_create(batch, ignore_conflicts=True)
                count += len(batch)
        
        self.stdout.write(self.style.SUCCESS(f'Successfully loaded {count} bank records.'))
