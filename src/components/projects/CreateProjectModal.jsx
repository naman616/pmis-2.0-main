import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Loader2, ChevronRight, ChevronLeft, Check } from 'lucide-react';
import Button from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { toast } from 'sonner';
import { useAuth } from '@/contexts/AuthContext';
import { useLanguage } from '@/contexts/LanguageContext';
import { SmartInput } from '@/components/ui/SmartInput';
import { useModalClose } from '@/hooks/useModalClose';
import userService from '@/api/services/userService';
import masterService from '@/api/services/masterService';

const STEPS = [
  { id: 1, title: 'General Info' },
  { id: 2, title: 'Location & Jurisdiction' },
  { id: 3, title: 'Classification' },
  { id: 4, title: 'Funding Pattern' },
];

export const CreateProjectModal = ({ isOpen, onClose, onSave }) => {
  const { t } = useLanguage();
  const { user } = useAuth();
  const [currentStep, setCurrentStep] = useState(1);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [direction, setDirection] = useState(0);

  // Authority assignment state
  const [authorityType, setAuthorityType] = useState('NA');
  const [subAdmins, setSubAdmins] = useState([]);
  const [selectedSubAdmins, setSelectedSubAdmins] = useState([]);
  const [loadingSubAdmins, setLoadingSubAdmins] = useState(false);

  // Master data state
  const [masterOptions, setMasterOptions] = useState({});
  const [loadingMasters, setLoadingMasters] = useState(false);

  // Use standard hook for Escape key closing
  useModalClose(isOpen, onClose);

  const [formData, setFormData] = useState({
    // Step 1: General
    name: '',
    description: '',
    status: 'Pending Admin Approval', // Default status
    startDate: '',
    endDate: '',
    budget: '',
    manager: user?.name || '',

    // Step 2: Location
    division: '',
    zone: '',
    subDivision: '',
    circle: '',
    district: '',
    town: '',

    // Step 3: Classification
    scheme: '',
    schemeType: '',
    workType: '',
    projectCategory: '',

    // Step 4: Funding (Array of objects)
    fundingPattern: [
      { id: 1, source: 'Government of India', amount: '' },
      { id: 2, source: 'Government of Karnataka', amount: '' },
      { id: 3, source: 'Financial Institutions (Loan)', amount: '' },
      { id: 4, source: 'ULB Share', amount: '' },
      { id: 5, source: 'RDPR', amount: '' },
    ],
  });

  const [errors, setErrors] = useState({});

  // Fetch sub-admins when authority type changes
  useEffect(() => {
    const fetchSubAdmins = async () => {
      if (authorityType === 'NA') {
        setSubAdmins([]);
        setSelectedSubAdmins([]);
        return;
      }

      setLoadingSubAdmins(true);
      try {
        const users = await userService.getUsersBySubAdminRole(authorityType);
        setSubAdmins(users);
      } catch (error) {
        console.error('Failed to fetch sub-admins:', error);
        toast.error('Failed to load sub-admins');
        setSubAdmins([]);
      } finally {
        setLoadingSubAdmins(false);
      }
    };

    fetchSubAdmins();
  }, [authorityType]);


  // Fetch all master data on mount
  useEffect(() => {
    const fetchAllMasters = async () => {
      setLoadingMasters(true);
      try {
        const data = await masterService.getAllMasterData();
        // Group by type
        const options = data.reduce((acc, item) => {
          if (!acc[item.type]) acc[item.type] = [];
          acc[item.type].push(item);
          return acc;
        }, {});
        setMasterOptions(options);
      } catch (error) {
        console.error('Failed to fetch master data:', error);
        toast.error('Failed to load dropdown options');
      } finally {
        setLoadingMasters(false);
      }
    };

    fetchAllMasters();
  }, []);

  const validateStep = (step) => {
    const newErrors = {};
    let isValid = true;

    if (step === 1) {
      if (!formData.name.trim()) newErrors.name = t('project.projectNameRequired');
      if (!formData.startDate) newErrors.startDate = t('project.startDateRequired');
      if (!formData.endDate) newErrors.endDate = t('project.endDateRequired');
      if (!formData.budget) newErrors.budget = t('project.validBudgetRequired');
      if (!authorityType) newErrors.authorityType = 'Authority type is required';
    }

    // Add validations for other steps as strictly or loosely as needed
    // For now, keeping it basic to allow navigation

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (validateStep(currentStep)) {
      setDirection(1);
      setCurrentStep((prev) => Math.min(prev + 1, STEPS.length));
    }
  };

  const handleBack = () => {
    setDirection(-1);
    setCurrentStep((prev) => Math.max(prev - 1, 1));
  };

  const updateFunding = (index, value) => {
    const newFunding = [...formData.fundingPattern];
    newFunding[index].amount = value;
    setFormData({ ...formData, fundingPattern: newFunding });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateStep(currentStep)) return;

    setIsSubmitting(true);
    try {
      const projectData = {
        ...formData,
        progress: 0,
        spent: 0,
        location: {
          // Combine detailed location into a display string or object
          address: `${formData.town}, ${formData.district}, ${formData.state || ''}`,
          ...formData.location
        },
        stakeholders: [],
        category: formData.projectCategory || 'General',
        authority_type: authorityType,
        assigned_sub_admins: selectedSubAdmins,

        // Map camelCase to snake_case for backend
        sub_division: formData.subDivision,
        scheme_type: formData.schemeType,
        work_type: formData.workType,
        project_category: formData.projectCategory,
      };

      await onSave(projectData);
      toast.success(t('project.createdSuccessfully'));
      onClose();
    } catch (error) {
      toast.error(t('project.failedToCreate'));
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
          className="w-full max-w-4xl bg-white rounded-2xl shadow-xl overflow-hidden flex flex-col max-h-[90vh]"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="p-6 border-b border-slate-100 flex justify-between items-center bg-white z-10">
            <div>
              <h2 className="text-2xl font-bold text-slate-900">Create New Project</h2>
              <p className="text-sm text-slate-500">Step {currentStep} of {STEPS.length}: {STEPS[currentStep - 1].title}</p>
            </div>
            <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
              <X size={24} className="text-slate-500" />
            </button>
          </div>

          {/* Progress Bar */}
          <div className="h-1 w-full bg-slate-100">
            <motion.div
              className="h-full bg-primary-600"
              initial={{ width: 0 }}
              animate={{ width: `${(currentStep / STEPS.length) * 100}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>

          {/* Form Content */}
          <div className="flex-1 overflow-y-auto p-6">
            <AnimatePresence mode="wait" custom={direction}>
              <motion.div
                key={currentStep}
                custom={direction}
                initial={{ x: direction * 20, opacity: 0 }}
                animate={{ x: 0, opacity: 1 }}
                exit={{ x: direction * -20, opacity: 0 }}
                transition={{ duration: 0.2 }}
                className="space-y-6"
              >
                {/* STEP 1: GENERAL INFO */}
                {currentStep === 1 && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="md:col-span-2">
                      <label className="block text-sm font-medium text-slate-700 mb-1">Project Name *</label>
                      <input
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        className={`w-full p-2 border rounded-lg ${errors.name ? 'border-red-500' : 'border-slate-200'}`}
                        placeholder="Enter project name"
                      />
                      {errors.name && <p className="text-xs text-red-500 mt-1">{errors.name}</p>}
                    </div>

                    <div className="md:col-span-2">
                      <SmartInput
                        label="Description"
                        value={formData.description}
                        onChange={(val) => setFormData({ ...formData, description: val })}
                        placeholder="Project description..."
                        rows={3}
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-slate-700 mb-1">Start Date *</label>
                      <input
                        type="date"
                        value={formData.startDate}
                        onChange={(e) => setFormData({ ...formData, startDate: e.target.value })}
                        className="w-full p-2 border border-slate-200 rounded-lg"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-slate-700 mb-1">End Date *</label>
                      <input
                        type="date"
                        value={formData.endDate}
                        onChange={(e) => setFormData({ ...formData, endDate: e.target.value })}
                        className="w-full p-2 border border-slate-200 rounded-lg"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-slate-700 mb-1">Project Cost (₹) *</label>
                      <input
                        type="number"
                        value={formData.budget}
                        onChange={(e) => setFormData({ ...formData, budget: e.target.value })}
                        className="w-full p-2 border border-slate-200 rounded-lg"
                        placeholder="0.00"
                      />
                    </div>

                    {/* Authority Type Selection */}
                    <div className="md:col-span-2">
                      <label className="block text-sm font-medium text-slate-700 mb-1">
                        Authority Type *
                      </label>
                      <select
                        value={authorityType}
                        onChange={(e) => {
                          setAuthorityType(e.target.value);
                          setSelectedSubAdmin('');
                        }}
                        className={`w-full p-2 border rounded-lg ${errors.authorityType ? 'border-red-500' : 'border-slate-200'
                          }`}
                      >
                        <option value="NA">N/A</option>
                        <option value="DIVISION">Division Master</option>
                        <option value="ZONE">Zone Master</option>
                        <option value="SUB_DIVISION">Sub-Division Master</option>
                        <option value="CIRCLE">Circle Master</option>
                        <option value="DISTRICT">District Master</option>
                        <option value="TOWN">Town Master</option>
                        <option value="SCHEME">Scheme Master</option>
                        <option value="SCHEME_TYPE">Scheme Type Master</option>
                        <option value="WORK_TYPE">Work Type Master</option>
                        <option value="PROJECT_CATEGORY">Project Category Master</option>
                        <option value="BANK">Bank Master</option>
                        <option value="CONTRACTOR">Contractor Master</option>
                        <option value="ETP">ETP Master</option>
                        <option value="DEPARTMENT">Department</option>
                      </select>
                      {errors.authorityType && (
                        <p className="text-xs text-red-500 mt-1">{errors.authorityType}</p>
                      )}
                    </div>

                    {/* Sub-Admin Selection */}
                    {authorityType !== 'NA' && (
                      <div className="md:col-span-2">
                        <label className="block text-sm font-medium text-slate-700 mb-2">
                          Assign to Sub-Admins (Required for Stage 1 Approval)
                        </label>
                        {loadingSubAdmins ? (
                          <div className="w-full p-2 border border-slate-200 rounded-lg flex items-center gap-2 text-slate-500">
                            <Loader2 size={16} className="animate-spin" />
                            Loading sub-admins...
                          </div>
                        ) : subAdmins.length === 0 ? (
                          <div className="w-full p-2 border border-slate-200 rounded-lg text-slate-500 text-sm">
                            No sub-admins found for this authority type
                          </div>
                        ) : (
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-40 overflow-y-auto p-3 border border-slate-200 rounded-lg bg-slate-50">
                            {subAdmins.map((admin) => (
                              <label key={admin.id} className="flex items-center gap-2 p-2 hover:bg-white rounded-md transition-colors cursor-pointer border border-transparent hover:border-slate-100">
                                <input
                                  type="checkbox"
                                  checked={selectedSubAdmins.includes(admin.id)}
                                  onChange={(e) => {
                                    if (e.target.checked) {
                                      setSelectedSubAdmins([...selectedSubAdmins, admin.id]);
                                    } else {
                                      setSelectedSubAdmins(selectedSubAdmins.filter(id => id !== admin.id));
                                    }
                                  }}
                                  className="rounded text-primary-600 focus:ring-primary-500"
                                />
                                <span className="text-sm text-slate-700">
                                  {admin.first_name} {admin.last_name}
                                </span>
                              </label>
                            ))}
                          </div>
                        )}
                      </div>
                    )}

                  </div>
                )}

                {/* STEP 2: LOCATION */}
                {currentStep === 2 && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {[
                      { label: 'Division', key: 'division', type: 'DIVISION' },
                      { label: 'Zone', key: 'zone', type: 'ZONE' },
                      { label: 'Sub Division', key: 'subDivision', type: 'SUB_DIVISION' },
                      { label: 'Circle', key: 'circle', type: 'CIRCLE' },
                      { label: 'District', key: 'district', type: 'DISTRICT' },
                      { label: 'Town', key: 'town', type: 'TOWN' },
                    ].map((field) => (
                      <div key={field.key}>
                        <label className="block text-sm font-medium text-slate-700 mb-1">{field.label}</label>
                        <select
                          value={formData[field.key]}
                          onChange={(e) => setFormData({ ...formData, [field.key]: e.target.value })}
                          className="w-full p-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                        >
                          <option value="">Select {field.label}</option>
                          {(masterOptions[field.type] || []).map(opt => (
                            <option key={opt.id} value={opt.name}>{opt.name}</option>
                          ))}
                        </select>
                      </div>
                    ))}
                  </div>
                )}

                {/* STEP 3: CLASSIFICATION */}
                {currentStep === 3 && (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {[
                      { label: 'Scheme', key: 'scheme', type: 'SCHEME' },
                      { label: 'Scheme Type', key: 'schemeType', type: 'SCHEME_TYPE' },
                      { label: 'Work Type', key: 'workType', type: 'WORK_TYPE' },
                      { label: 'Project Category', key: 'projectCategory', type: 'PROJECT_CATEGORY' },
                    ].map((field) => (
                      <div key={field.key}>
                        <label className="block text-sm font-medium text-slate-700 mb-1">{field.label}</label>
                        <select
                          value={formData[field.key]}
                          onChange={(e) => setFormData({ ...formData, [field.key]: e.target.value })}
                          className="w-full p-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                        >
                          <option value="">Select {field.label}</option>
                          {(masterOptions[field.type] || []).map(opt => (
                            <option key={opt.id} value={opt.name}>{opt.name}</option>
                          ))}
                        </select>
                      </div>
                    ))}
                  </div>
                )}

                {/* STEP 4: FUNDING */}
                {currentStep === 4 && (
                  <div className="space-y-4">
                    <h3 className="font-medium text-slate-900">Add Funding Pattern</h3>
                    <div className="border border-slate-200 rounded-lg overflow-hidden">
                      <table className="w-full text-sm text-left">
                        <thead className="bg-slate-50 text-slate-700">
                          <tr>
                            <th className="p-3 font-medium">Source</th>
                            <th className="p-3 font-medium">Amount (₹)</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                          {formData.fundingPattern.map((item, idx) => (
                            <tr key={item.id}>
                              <td className="p-3 text-slate-600">{item.source}</td>
                              <td className="p-3">
                                <input
                                  type="number"
                                  value={item.amount}
                                  onChange={(e) => updateFunding(idx, e.target.value)}
                                  className="w-full p-1.5 border border-slate-200 rounded bg-transparent focus:bg-white transition-colors"
                                  placeholder="0.00"
                                />
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </motion.div>
            </AnimatePresence>
          </div>

          {/* Footer */}
          <div className="p-6 border-t border-slate-100 bg-slate-50 flex justify-between">
            <Button
              variant="outline"
              onClick={currentStep === 1 ? onClose : handleBack}
              disabled={isSubmitting}
            >
              {currentStep === 1 ? 'Cancel' : 'Back'}
            </Button>

            {currentStep < STEPS.length ? (
              <Button onClick={handleNext} className="bg-primary-950 text-white hover:bg-primary-900">
                Next Step <ChevronRight size={16} className="ml-1" />
              </Button>
            ) : (
              <Button onClick={handleSubmit} disabled={isSubmitting} className="bg-green-600 text-white hover:bg-green-700">
                {isSubmitting ? <Loader2 className="animate-spin" /> : 'Create Project'}
              </Button>
            )}
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>,
    document.body
  );
};



