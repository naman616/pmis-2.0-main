from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class User(AbstractUser):
    class Roles(models.TextChoices):
        SPV_OFFICIAL = 'SPV_Official', 'SPV Official'
        PMNC_TEAM = 'PMNC_Team', 'PMNC Team'
        EPC_CONTRACTOR = 'EPC_Contractor', 'EPC Contractor'
        CONSULTANT_DESIGN = 'Consultant_Design', 'Design Consultant'
        GOVT_DEPARTMENT = 'Govt_Department', 'Government Department'
        NICDC_HQ = 'NICDC_HQ', 'NICDC HQ'
    
    class SubAdminRoles(models.TextChoices):
        DIVISION = 'DIVISION', 'Division Master'
        ZONE = 'ZONE', 'Zone Master'
        SUB_DIVISION = 'SUB_DIVISION', 'Sub-Division Master'
        CIRCLE = 'CIRCLE', 'Circle Master'
        DISTRICT = 'DISTRICT', 'District Master'
        TOWN = 'TOWN', 'Town Master'
        SCHEME = 'SCHEME', 'Scheme Master'
        SCHEME_TYPE = 'SCHEME_TYPE', 'Scheme Type Master'
        WORK_TYPE = 'WORK_TYPE', 'Work Type Master'
        PROJECT_CATEGORY = 'PROJECT_CATEGORY', 'Project Category Master'
        BANK = 'BANK', 'Bank Master'
        CONTRACTOR = 'CONTRACTOR', 'Contractor Master'
        ETP = 'ETP', 'ETP Master'
        DEPARTMENT = 'DEPARTMENT', 'Department' # Keeping for backward compatibility
    
    class AccountStatus(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        PENDING_INVITE = 'PENDING_INVITE', 'Pending Invite Acceptance'
        PENDING_APPROVAL = 'PENDING_APPROVAL', 'Pending Admin Approval'
        DISABLED = 'DISABLED', 'Disabled'

    # Core Role Field
    role = models.CharField(
        max_length=50,
        choices=Roles.choices,
        default=Roles.SPV_OFFICIAL,
        help_text="Designates the functional role of the user."
    )

    # Sub Admin Role (Optional)
    sub_admin_role = models.CharField(
        max_length=50,
        choices=SubAdminRoles.choices,
        null=True,
        blank=True,
        help_text="Optional sub-admin role classification."
    )
    
    # Account Status (for invite/approval workflow)
    account_status = models.CharField(
        max_length=20,
        choices=AccountStatus.choices,
        default=AccountStatus.ACTIVE,
        help_text="Current status of the user account."
    )
    
    # Invite Token (for internal user invite workflow)
    invite_token = models.UUIDField(null=True, blank=True, unique=True)
    invite_expires_at = models.DateTimeField(null=True, blank=True)
    
    # Approval Tracking (for contractor approval workflow)
    approved_by = models.ForeignKey(
        'self', 
        null=True, 
        blank=True, 
        on_delete=models.SET_NULL,
        related_name='approved_users'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, default='')
    
    # Basic Contact Info
    department = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    designation = models.CharField(max_length=100, blank=True, null=True)
    
    # Contractor-Specific Fields (populated only for EPC_Contractor role)
    contractor_id = models.CharField(
        max_length=100, 
        blank=True, 
        null=True, 
        help_text="Internal Contractor Profile ID"
    )
    
    # Legal Identifiers
    pan_number = models.CharField(max_length=10, blank=True, null=True, help_text="PAN Number")
    gstin_number = models.CharField(max_length=15, blank=True, null=True, help_text="GSTIN Number")
    eproc_number = models.CharField(max_length=50, blank=True, null=True, help_text="e-Procurement Number")
    
    # Company Details
    company_name = models.CharField(max_length=255, blank=True, null=True)
    
    # Address (Split Fields)
    building_number = models.CharField(max_length=100, blank=True, null=True)
    street = models.CharField(max_length=255, blank=True, null=True)
    area = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True, default='India')
    zip_code = models.CharField(max_length=10, blank=True, null=True)
    
    # Bank Details (Required for Bill Payment module)
    bank_name = models.CharField(max_length=255, blank=True, null=True)
    bank_branch = models.CharField(max_length=255, blank=True, null=True)
    ifsc_code = models.CharField(max_length=11, blank=True, null=True, help_text="IFSC Code")
    account_number = models.CharField(max_length=20, blank=True, null=True)
    account_type = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        choices=[
            ('SAVINGS', 'Savings'),
            ('CURRENT', 'Current'),
            ('OTHER', 'Other'),
        ]
    )


    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def full_address(self):
        """Returns formatted full address."""
        parts = [
            self.building_number,
            self.street,
            self.area,
            self.city,
            self.state,
            self.country,
            self.zip_code
        ]
        return ', '.join(filter(None, parts))
    
    @property
    def is_contractor(self):
        return self.role == self.Roles.EPC_CONTRACTOR
    
    @property
    def can_login(self):
        """Check if user is allowed to login."""
        return self.account_status == self.AccountStatus.ACTIVE and self.is_active
    
    def generate_invite_token(self):
        """Generate a new invite token."""
        from django.utils import timezone
        from datetime import timedelta
        
        self.invite_token = uuid.uuid4()
        self.invite_expires_at = timezone.now() + timedelta(days=7)  # 7 day expiry
        self.save(update_fields=['invite_token', 'invite_expires_at'])
        return self.invite_token
    
    def accept_invite(self, password):
        """Accept invite and set password."""
        from django.utils import timezone
        
        if not self.invite_token:
            raise ValueError("No invite token found.")
        
        if self.invite_expires_at and timezone.now() > self.invite_expires_at:
            raise ValueError("Invite link has expired.")
        
        self.set_password(password)
        self.account_status = self.AccountStatus.ACTIVE
        self.invite_token = None
        self.invite_expires_at = None
        self.save()


class BankBranch(models.Model):
    ifsc = models.CharField(max_length=11, primary_key=True, help_text="IFSC Code")
    bank_name = models.CharField(max_length=255, db_index=True)
    branch = models.CharField(max_length=255)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        verbose_name = 'Bank Branch'
        verbose_name_plural = 'Bank Branches'
        indexes = [
            models.Index(fields=['bank_name']),
        ]

    def __str__(self):
        return f"{self.bank_name} - {self.branch} ({self.ifsc})"
