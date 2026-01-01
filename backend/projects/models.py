from django.db import models

class Project(models.Model):
    STATUS_CHOICES = [
        ('Pending Admin Approval', 'Pending Admin Approval'),
        ('Pending Sub-Admin Approval', 'Pending Sub-Admin Approval'),
        ('Planning', 'Planning'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('On Hold', 'On Hold'),
        ('Rejected', 'Rejected'),
    ]
    
    AUTHORITY_TYPE_CHOICES = [
        ('DIVISION', 'Division Master'),
        ('ZONE', 'Zone Master'),
        ('SUB_DIVISION', 'Sub-Division Master'),
        ('CIRCLE', 'Circle Master'),
        ('DISTRICT', 'District Master'),
        ('TOWN', 'Town Master'),
        ('SCHEME', 'Scheme Master'),
        ('SCHEME_TYPE', 'Scheme Type Master'),
        ('WORK_TYPE', 'Work Type Master'),
        ('PROJECT_CATEGORY', 'Project Category Master'),
        ('BANK', 'Bank Master'),
        ('CONTRACTOR', 'Contractor Master'),
        ('ETP', 'ETP Master'),
        ('DEPARTMENT', 'Department'),
        ('NA', 'N/A'),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending Admin Approval')
    
    # Authority Assignment
    authority_type = models.CharField(
        max_length=20,
        choices=AUTHORITY_TYPE_CHOICES,
        default='NA',
        help_text="Type of authority this project falls under"
    )
    
    # Approval Workflow (New Multi-Stage)
    assigned_sub_admins = models.ManyToManyField(
        'users.User', 
        related_name='projects_to_sub_approve', 
        blank=True,
        help_text="Sub-Admins assigned to approve this project"
    )
    assigned_admins = models.ManyToManyField(
        'users.User', 
        related_name='projects_to_admin_approve', 
        blank=True,
        help_text="Admins assigned for final approval"
    )
    current_approval_stage = models.CharField(
        max_length=20, 
        choices=[
            ('SUB_ADMIN', 'Sub-Admin Stage'),
            ('ADMIN', 'Admin Stage'),
            ('COMPLETED', 'Completed')
        ],
        default='SUB_ADMIN'
    )

    # Legacy fields (keeping for compatibility during transition if needed, but will migrate logic)
    admin_notes = models.TextField(blank=True, help_text="Notes from Super Admin")
    assigned_sub_admin = models.ForeignKey(
        'users.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='assigned_projects',
        help_text="Legacy: Single Sub-Admin assigned"
    )
    sub_admin_status = models.CharField(max_length=50, default='Pending', choices=[
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected')
    ])
    sub_admin_notes = models.TextField(blank=True, help_text="Notes from Sub-Admin")
    
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    progress = models.FloatField(default=0.0)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    spent = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Location fields
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)
    address = models.CharField(max_length=500, blank=True)
    
    division = models.CharField(max_length=100, blank=True)
    zone = models.CharField(max_length=100, blank=True)
    sub_division = models.CharField(max_length=100, blank=True)
    circle = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    town = models.CharField(max_length=100, blank=True)
    
    # Classification fields
    scheme = models.CharField(max_length=100, blank=True)
    scheme_type = models.CharField(max_length=100, blank=True)
    work_type = models.CharField(max_length=100, blank=True)
    project_category = models.CharField(max_length=100, blank=True)
    
    # Metadata
    manager = models.CharField(max_length=255, blank=True)
    stakeholders = models.JSONField(default=list, blank=True) # Check list of strings
    category = models.CharField(max_length=100, blank=True)
    land_acquisition_status = models.FloatField(default=0.0)
    
    created_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_projects',
        help_text="User who created this project"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class MasterData(models.Model):
    MASTER_TYPES = [
        ('DIVISION', 'Division Master'),
        ('ZONE', 'Zone Master'),
        ('SUB_DIVISION', 'Sub-Division Master'),
        ('CIRCLE', 'Circle Master'),
        ('DISTRICT', 'District Master'),
        ('TOWN', 'Town Master'),
        ('SCHEME', 'Scheme Master'),
        ('SCHEME_TYPE', 'Scheme Type Master'),
        ('WORK_TYPE', 'Work Type Master'),
        ('PROJECT_CATEGORY', 'Project Category Master'),
        ('BANK', 'Bank Master'),
        ('CONTRACTOR', 'Contractor Master'),
        ('ETP', 'ETP Master'),
    ]
    
    type = models.CharField(max_length=50, choices=MASTER_TYPES)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, blank=True, null=True)
    
    class Meta:
        verbose_name = 'Master Data'
        verbose_name_plural = 'Master Data'
        unique_together = ('type', 'name')

    def __str__(self):
        return f"{self.get_type_display()}: {self.name}"

class ProjectApproval(models.Model):
    STAGE_CHOICES = [
        ('SUB_ADMIN', 'Sub-Admin'),
        ('ADMIN', 'Admin'),
    ]
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='approvals')
    approver = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='project_approvals')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('project', 'approver', 'stage')
        ordering = ['created_at']

    def __str__(self):
        return f"{self.project.name} - {self.approver.username} ({self.stage})"
