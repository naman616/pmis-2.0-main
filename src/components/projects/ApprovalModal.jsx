import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Loader2, Check, AlertTriangle, UserPlus } from 'lucide-react';
import Button from '@/components/ui/Button';
import { toast } from 'sonner';
import projectService from '@/api/services/projectService';
import userService from '@/api/services/userService';
import api from '@/api/client';

export const ApprovalModal = ({ isOpen, onClose, project, onUpdate }) => {
    const [action, setAction] = useState(null); // 'approve', 'reject', 'send_back'
    const [notes, setNotes] = useState('');
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [allAdmins, setAllAdmins] = useState([]);
    const [selectedAdmins, setSelectedAdmins] = useState([]);
    const [isLoadingAdmins, setIsLoadingAdmins] = useState(false);

    useEffect(() => {
        if (isOpen && project?.current_approval_stage === 'SUB_ADMIN' && action === 'approve') {
            fetchAdmins();
        }
    }, [isOpen, action, project]);

    const fetchAdmins = async () => {
        setIsLoadingAdmins(true);
        try {
            const spvAdmins = await userService.getUsersByRole('SPV_Official');
            const hqAdmins = await userService.getUsersByRole('NICDC_HQ');
            const combined = [
                ...(spvAdmins.results || spvAdmins),
                ...(hqAdmins.results || hqAdmins)
            ];
            const unique = Array.from(new Map(combined.map(u => [u.id, u])).values());
            setAllAdmins(unique);
        } catch (error) {
            console.error('Failed to fetch admins:', error);
            toast.error('Failed to load admins');
        } finally {
            setIsLoadingAdmins(false);
        }
    };

    const handleSubmit = async () => {
        if (action === 'approve' && project.current_approval_stage === 'SUB_ADMIN' && selectedAdmins.length === 0) {
            toast.error('Please select at least one Admin for final approval');
            return;
        }

        setIsSubmitting(true);
        try {
            if (action === 'approve') {
                const endpoint = project.current_approval_stage === 'SUB_ADMIN'
                    ? `/projects/${project.id}/sub-admin-approve/`
                    : `/projects/${project.id}/approve/`;

                const payload = { notes: notes };
                if (project.current_approval_stage === 'SUB_ADMIN') {
                    payload.assigned_admins = selectedAdmins;
                }

                await api.post(endpoint, payload);
                toast.success('Project approved');
            } else {
                await api.post(`/projects/${project.id}/reject/`, {
                    type: action,
                    notes: notes
                });
                toast.success(action === 'reject' ? 'Project rejected' : 'Project sent back to planning');
            }
            onUpdate();
            onClose();
        } catch (error) {
            console.error('Action failed:', error);
            toast.error('Failed to process request');
        } finally {
            setIsSubmitting(false);
        }
    };

    if (!isOpen) return null;

    return createPortal(
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/40 backdrop-blur-sm p-4"
            >
                <motion.div
                    initial={{ opacity: 0, scale: 0.95, y: 20 }}
                    animate={{ opacity: 1, scale: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95, y: 20 }}
                    className="w-full max-w-lg bg-white rounded-2xl shadow-xl overflow-hidden"
                    onClick={(e) => e.stopPropagation()}
                >
                    <div className="p-6 border-b border-slate-100 flex justify-between items-center">
                        <h2 className="text-xl font-bold text-slate-900">Project Approval</h2>
                        <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                            <X size={20} className="text-slate-500" />
                        </button>
                    </div>

                    <div className="p-6 space-y-6">
                        {!action ? (
                            <div className="grid grid-cols-1 gap-4">
                                <button
                                    onClick={() => setAction('approve')}
                                    className="p-4 border border-slate-200 rounded-xl hover:border-green-500 hover:bg-green-50 transition-all text-left flex items-center gap-4 group"
                                >
                                    <div className="w-10 h-10 rounded-full bg-green-100 text-green-600 flex items-center justify-center group-hover:scale-110 transition-transform">
                                        <Check size={20} />
                                    </div>
                                    <div>
                                        <h3 className="font-semibold text-slate-900">Approve Project</h3>
                                        <p className="text-sm text-slate-500">Final approval to move project to Planning phase</p>
                                    </div>
                                </button>

                                <button
                                    onClick={() => setAction('send_back')}
                                    className="p-4 border border-slate-200 rounded-xl hover:border-yellow-500 hover:bg-yellow-50 transition-all text-left flex items-center gap-4 group"
                                >
                                    <div className="w-10 h-10 rounded-full bg-yellow-100 text-yellow-600 flex items-center justify-center group-hover:scale-110 transition-transform">
                                        <AlertTriangle size={20} />
                                    </div>
                                    <div>
                                        <h3 className="font-semibold text-slate-900">Send Back</h3>
                                        <p className="text-sm text-slate-500">Return to planning with notes</p>
                                    </div>
                                </button>

                                <button
                                    onClick={() => setAction('reject')}
                                    className="p-4 border border-slate-200 rounded-xl hover:border-red-500 hover:bg-red-50 transition-all text-left flex items-center gap-4 group"
                                >
                                    <div className="w-10 h-10 rounded-full bg-red-100 text-red-600 flex items-center justify-center group-hover:scale-110 transition-transform">
                                        <X size={20} />
                                    </div>
                                    <div>
                                        <h3 className="font-semibold text-slate-900">Reject Project</h3>
                                        <p className="text-sm text-slate-500">Permanently reject this project</p>
                                    </div>
                                </button>
                            </div>
                        ) : (
                            <div className="space-y-4">
                                <div className="flex items-center gap-2 text-sm text-slate-500 mb-4">
                                    <button onClick={() => setAction(null)} className="hover:text-slate-900 hover:underline">
                                        Back to options
                                    </button>
                                    <span>/</span>
                                    <span className="capitalize font-medium text-slate-900">{action.replace('_', ' ')}</span>
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-1">
                                        {action === 'approve' ? 'Notes (Optional)' : 'Reason / Notes *'}
                                    </label>
                                    <textarea
                                        value={notes}
                                        onChange={(e) => setNotes(e.target.value)}
                                        rows={4}
                                        className="w-full p-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 focus:outline-none resize-none"
                                        placeholder="Add your comments here..."
                                    />
                                </div>

                                {action === 'approve' && project.current_approval_stage === 'SUB_ADMIN' && (
                                    <div className="space-y-4 pt-4 border-t border-slate-100">
                                        <label className="block text-sm font-semibold text-slate-700">
                                            Assign to Admins for Final Approval *
                                        </label>
                                        {isLoadingAdmins ? (
                                            <div className="flex items-center gap-2 text-slate-500 text-sm">
                                                <Loader2 size={16} className="animate-spin" />
                                                Loading admins...
                                            </div>
                                        ) : (
                                            <div className="grid grid-cols-1 gap-2 max-h-48 overflow-y-auto p-3 border border-slate-200 rounded-xl bg-slate-50">
                                                {allAdmins.map((admin) => (
                                                    <label key={admin.id} className="flex items-center gap-3 p-2 hover:bg-white rounded-lg cursor-pointer transition-colors border border-transparent hover:border-slate-200">
                                                        <input
                                                            type="checkbox"
                                                            checked={selectedAdmins.includes(admin.id)}
                                                            onChange={(e) => {
                                                                if (e.target.checked) {
                                                                    setSelectedAdmins([...selectedAdmins, admin.id]);
                                                                } else {
                                                                    setSelectedAdmins(selectedAdmins.filter(id => id !== admin.id));
                                                                }
                                                            }}
                                                            className="w-4 h-4 rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                                                        />
                                                        <div className="flex flex-col">
                                                            <span className="text-sm font-medium text-slate-900">{admin.first_name} {admin.last_name}</span>
                                                            <span className="text-xs text-slate-500">{admin.role}</span>
                                                        </div>
                                                    </label>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                )}
                            </div>
                        )}
                    </div>

                    {action && (
                        <div className="p-6 border-t border-slate-100 bg-slate-50 flex justify-end gap-3">
                            <Button variant="outline" onClick={() => setAction(null)} disabled={isSubmitting}>
                                Cancel
                            </Button>
                            <Button
                                onClick={handleSubmit}
                                disabled={isSubmitting || (action !== 'approve' && !notes)}
                                className={
                                    action === 'approve' ? 'bg-green-600 hover:bg-green-700 text-white' :
                                        action === 'send_back' ? 'bg-yellow-600 hover:bg-yellow-700 text-white' :
                                            'bg-red-600 hover:bg-red-700 text-white'
                                }
                            >
                                {isSubmitting ? <Loader2 className="animate-spin" /> : 'Confirm'}
                            </Button>
                        </div>
                    )}
                </motion.div>
            </motion.div>
        </AnimatePresence>,
        document.body
    );
};
