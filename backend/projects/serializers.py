from rest_framework import serializers
from .models import Project, MasterData, ProjectApproval
from django.contrib.auth import get_user_model

User = get_user_model()

class UserMinimalSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'full_name']

    def get_full_name(self, obj):
        return obj.get_full_name()

class ProjectApprovalSerializer(serializers.ModelSerializer):
    approver_details = UserMinimalSerializer(source='approver', read_only=True)
    
    class Meta:
        model = ProjectApproval
        fields = ['id', 'approver', 'approver_details', 'stage', 'status', 'notes', 'updated_at']

class ProjectSerializer(serializers.ModelSerializer):
    location = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = [
            'id', 'name', 'description', 'status', 
            'start_date', 'end_date', 'progress', 
            'budget', 'spent', 'location', 
            'manager', 'stakeholders', 'category', 
            'land_acquisition_status',
            # New fields
            'division', 'zone', 'sub_division', 'circle', 'district', 'town',
            'scheme', 'scheme_type', 'work_type', 'project_category',
            # Authority Assignment
            'authority_type',
            # Approval Fields (New)
            'assigned_sub_admins', 'assigned_admins', 'current_approval_stage',
            'approvals', 'assigned_sub_admins_details', 'assigned_admins_details',
            # Legacy Fields
            'admin_notes', 'assigned_sub_admin', 
            'sub_admin_status', 'sub_admin_notes',
            'created_by'
        ]
    
    approvals = ProjectApprovalSerializer(many=True, read_only=True)
    assigned_sub_admins_details = UserMinimalSerializer(source='assigned_sub_admins', many=True, read_only=True)
    assigned_admins_details = UserMinimalSerializer(source='assigned_admins', many=True, read_only=True)

    def get_location(self, obj):
        if obj.lat is not None and obj.lng is not None:
            return {
                "lat": obj.lat,
                "lng": obj.lng,
                "address": obj.address
            }
        return None

class MasterDataSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = MasterData
        fields = ['id', 'type', 'type_display', 'name', 'code']
