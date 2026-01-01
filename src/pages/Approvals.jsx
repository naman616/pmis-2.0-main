import { useState, useEffect } from 'react';
import { useLanguage } from '@/contexts/LanguageContext';
import { useAuth } from '@/contexts/AuthContext';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';
import projectService from '@/api/services/projectService';
import { EmptyState } from '@/components/ui/EmptyState';
import { CheckCircle, Clock, AlertCircle } from 'lucide-react';
import Button from '@/components/ui/Button';
import { motion } from 'framer-motion';
import { getStatusColor } from '@/lib/colors';
import { toast } from 'sonner';
import { ApprovalModal } from '@/components/projects/ApprovalModal';
import api from '@/api/client';

const Approvals = () => {
    const { t } = useLanguage();
    const { user } = useAuth();
    const [projects, setProjects] = useState([]);
    const [loading, setLoading] = useState(true);
    const [isApprovalModalOpen, setIsApprovalModalOpen] = useState(false);
    const [projectToApprove, setProjectToApprove] = useState(null);

    const fetchProjects = async () => {
        try {
            const data = await projectService.getAllProjects();
            // Filter for pending projects relevant to the user
            const pending = data.filter(p => {
                // Check if user is an assigned approver for the current stage
                const myApproval = p.approvals?.find(a =>
                    a.approver === user?.id &&
                    a.stage === p.current_approval_stage &&
                    a.status === 'Pending'
                );
                return !!myApproval;
            });
            setProjects(pending);
        } catch (error) {
            console.error('Failed to load projects:', error);
            toast.error('Failed to load approvals');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchProjects();
    }, [user]);

    const getStatusBadgeColor = (status) => {
        const statusColors = getStatusColor(status);
        return `${statusColors.bg} ${statusColors.text}`;
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-primary-950">Approvals</h1>
                    <p className="text-gray-600 mt-1">Manage project approvals</p>
                </div>
            </div>

            {projects.length === 0 ? (
                <Card>
                    <CardContent>
                        <EmptyState
                            icon={CheckCircle}
                            title="No Pending Approvals"
                            description="You have no projects waiting for your approval."
                        />
                    </CardContent>
                </Card>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {projects.map((project) => (
                        <motion.div
                            key={project.id}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.3 }}
                        >
                            <Card className="h-full hover:shadow-lg transition-shadow">
                                <CardHeader>
                                    <div className="flex items-start justify-between">
                                        <div className="flex-1">
                                            <CardTitle className="text-lg mb-2">{project.name}</CardTitle>
                                            <p className="text-sm text-gray-600 line-clamp-2">{project.description}</p>
                                        </div>
                                        <span className={`px-2 py-1 rounded text-xs font-medium ${getStatusBadgeColor(project.status)}`}>
                                            {project.status}
                                        </span>
                                    </div>
                                </CardHeader>
                                <CardContent>
                                    <div className="space-y-4">
                                        <div className="flex items-center gap-2 text-sm text-gray-600">
                                            <Clock size={16} />
                                            <span>Submitted: {new Date(project.created_at).toLocaleDateString()}</span>
                                        </div>

                                        {project.approvals?.length > 0 && (
                                            <div className="space-y-2">
                                                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Approval Progress</p>
                                                <div className="flex flex-wrap gap-1">
                                                    {project.approvals.map((app, idx) => (
                                                        <div
                                                            key={idx}
                                                            className={`w-2 h-2 rounded-full ${app.status === 'Approved' ? 'bg-green-500' :
                                                                    app.status === 'Rejected' ? 'bg-red-500' : 'bg-slate-200'
                                                                }`}
                                                            title={`${app.approver_details?.full_name} (${app.stage}): ${app.status}`}
                                                        />
                                                    ))}
                                                </div>
                                            </div>
                                        )}

                                        {/* Review & Approve Action */}
                                        <Button
                                            onClick={() => {
                                                setProjectToApprove(project);
                                                setIsApprovalModalOpen(true);
                                            }}
                                            className="w-full bg-primary-600 hover:bg-primary-700 text-white"
                                        >
                                            Review & Approve
                                        </Button>
                                    </div>
                                </CardContent>
                            </Card>
                        </motion.div>
                    ))}
                </div>
            )}

            <ApprovalModal
                isOpen={isApprovalModalOpen}
                onClose={() => setIsApprovalModalOpen(false)}
                project={projectToApprove}
                onUpdate={fetchProjects}
            />
        </div>
    );
};

export default Approvals;
