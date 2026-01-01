from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import Project, MasterData, ProjectApproval
from .serializers import ProjectSerializer, MasterDataSerializer
from communications.services import NotificationService

User = get_user_model()

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['SPV_Official', 'NICDC_HQ']:
            return Project.objects.all()
        
        # Sub-admins/Admins see projects assigned to them
        # Contractors see projects they created
        from django.db.models import Q
        return Project.objects.filter(
            Q(assigned_sub_admins=user) | Q(assigned_admins=user) | Q(created_by=user)
        ).distinct()

    def _notify_admins(self, project, title, message):
        """Helper to notify all Super-Admins."""
        admins = User.objects.filter(role__in=['SPV_Official', 'NICDC_HQ'])
        for admin in admins:
            NotificationService.notify_user(
                user=admin,
                notification_type='PENDING_APPROVAL',
                title=title,
                message=message,
                context_object=project,
                deep_link='/approvals'
            )

    def perform_create(self, serializer):
        sub_admins = serializer.validated_data.get('assigned_sub_admins', [])
        
        project = serializer.save(created_by=self.request.user)
        
        # Create ProjectApproval records for all assigned sub-admins
        for sub_admin in sub_admins:
            ProjectApproval.objects.get_or_create(
                project=project,
                approver=sub_admin,
                stage='SUB_ADMIN',
                defaults={'status': 'Pending'}
            )
            NotificationService.notify_user(
                user=sub_admin,
                notification_type='PENDING_APPROVAL',
                title="New Project for Approval",
                message=f"Project '{project.name}' has been assigned to you for approval.",
                context_object=project,
                deep_link='/approvals'
            )


        # Initial status logic
        if sub_admins:
            project.status = 'Pending Sub-Admin Approval'
            project.current_approval_stage = 'SUB_ADMIN'
        else:
            # If no sub-admins, it goes straight to Planning (or we could require admins, but the flow says sub-admin sends to admin)
            project.status = 'Planning'
            project.current_approval_stage = 'COMPLETED'
        project.save()

    @action(detail=True, methods=['post'], url_path='approve')
    def approve_project(self, request, pk=None):
        """Admin stage approval (one of multiple)."""
        project = self.get_object()
        
        approval = ProjectApproval.objects.filter(
            project=project, 
            approver=request.user, 
            stage='ADMIN'
        ).first()

        if not approval:
             return Response({"error": "Permission denied. You are not an assigned Admin for this project."}, status=status.HTTP_403_FORBIDDEN)

        notes = request.data.get('notes', '')
        approval.status = 'Approved'
        approval.notes = notes
        approval.save()

        # Check if all admins have approved
        pending_admin_approvals = ProjectApproval.objects.filter(
            project=project, 
            stage='ADMIN', 
            status='Pending'
        ).exists()

        if not pending_admin_approvals:
            project.status = 'Planning'
            project.current_approval_stage = 'COMPLETED'
            project.save()

        return Response(ProjectSerializer(project).data)

    @action(detail=True, methods=['post'], url_path='reject')
    def reject_project(self, request, pk=None):
        """Admin or Sub-Admin rejects project."""
        project = self.get_object()
        
        # Check permissions: Either Super-Admin or one of the assigned Sub-Admins
        is_super_admin = request.user.role in ['SPV_Official', 'NICDC_HQ']
        is_assigned_sub_admin = project.assigned_sub_admins.filter(id=request.user.id).exists()

        if not (is_super_admin or is_assigned_sub_admin):
             return Response({"error": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

        notes = request.data.get('notes', '')
        action_type = request.data.get('type', 'reject') # 'reject' or 'send_back'

        if action_type == 'send_back':
            project.status = 'Planning' # Send back to planning/draft
        else:
            project.status = 'Rejected'
            
        if is_super_admin:
            project.admin_notes = notes
        else:
            project.sub_admin_notes = notes
            project.sub_admin_status = 'Rejected'

        project.save()

        return Response(ProjectSerializer(project).data)

    @action(detail=True, methods=['post'], url_path='sub-admin-approve')
    def sub_admin_approve(self, request, pk=None):
        """Sub-Admin stage approval (one of multiple)."""
        project = self.get_object()
        
        approval = ProjectApproval.objects.filter(
            project=project, 
            approver=request.user, 
            stage='SUB_ADMIN'
        ).first()

        if not approval:
             return Response({"error": "Permission denied. You are not an assigned Sub-Admin for this project."}, status=status.HTTP_403_FORBIDDEN)

        notes = request.data.get('notes', '')
        approval.status = 'Approved'
        approval.notes = notes
        approval.save()

        # Check if all sub-admins have approved
        pending_sub_approvals = ProjectApproval.objects.filter(
            project=project, 
            stage='SUB_ADMIN', 
            status='Pending'
        ).exists()

        if not pending_sub_approvals:
            project.status = 'Pending Admin Approval'
            project.current_approval_stage = 'ADMIN'
            project.save()
            
            # Handle admin assignment from sub-admin
            assigned_admin_ids = request.data.get('assigned_admins', [])
            if assigned_admin_ids:
                admins = User.objects.filter(id__in=assigned_admin_ids)
                project.assigned_admins.set(admins)
                
                # Create ProjectApproval records for these admins
                for admin in admins:
                    ProjectApproval.objects.get_or_create(
                        project=project,
                        approver=admin,
                        stage='ADMIN',
                        defaults={'status': 'Pending'}
                    )

            # Notify all assigned admins
            for admin_approval in ProjectApproval.objects.filter(project=project, stage='ADMIN'):
                NotificationService.notify_user(
                    user=admin_approval.approver,
                    notification_type='PENDING_APPROVAL',
                    title="Project Forwarded for Final Approval",
                    message=f"All sub-admins have approved project '{project.name}'. It is now pending your final review.",
                    context_object=project,
                    deep_link='/approvals'
                )

        return Response(ProjectSerializer(project).data)

class MasterDataViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MasterData.objects.all()
    serializer_class = MasterDataSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        queryset = MasterData.objects.all()
        master_type = self.request.query_params.get('type')
        if master_type:
            queryset = queryset.filter(type=master_type)
        return queryset.order_by('name')
