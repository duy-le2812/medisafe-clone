import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import toast, { Toaster } from 'react-hot-toast';
import { 
  LogOut, Pill, CalendarClock, ClipboardList, BarChart3, LayoutDashboard, 
  Plus, Loader2, Edit, Trash2, CheckCircle2, AlertTriangle, Clock, Calendar, 
  RefreshCw, X, AlertCircle, ArrowRight
} from 'lucide-react';
import medicationService from '../../api/medicationService';
import { scheduleService, logService, statsService } from '../../api/otherServices';

const Dashboard = () => {
  const { logout } = useAuth();
  const navigate = useNavigate();

  // View state
  const [activeView, setActiveView] = useState('overview');

  // Data state
  const [medications, setMedications] = useState([]);
  const [schedules, setSchedules] = useState([]);
  const [logs, setLogs] = useState([]);
  const [stats, setStats] = useState({ taken_percentage: 0, skipped_percentage: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  // Helper date generators
  const getTodayISO = () => new Date().toISOString().split('T')[0];
  const getFutureISO = (days = 30) => new Date(Date.now() + days * 24 * 60 * 60 * 1000).toISOString().split('T')[0];

  // Form state - Medication Create
  const [medForm, setMedForm] = useState({ 
    name: '', form: '', dosage: '', stock: '', 
    start_date: getTodayISO(), end_date: getFutureISO(30) 
  });
  const [medSubmitting, setMedSubmitting] = useState(false);

  // Form state - Medication Edit
  const [editingMed, setEditingMed] = useState(null);
  const [editMedForm, setEditMedForm] = useState({ 
    id: null, name: '', form: '', dosage: '', stock: '', start_date: '', end_date: '' 
  });
  const [editMedSubmitting, setEditMedSubmitting] = useState(false);

  // Form state - Schedule Create
  const [schedForm, setSchedForm] = useState({ medication_id: '', frequency: '', time_to_take: '' });
  const [schedSubmitting, setSchedSubmitting] = useState(false);

  // Form state - Schedule Edit
  const [editingSched, setEditingSched] = useState(null);
  const [editSchedForm, setEditSchedForm] = useState({ id: null, medication_id: '', frequency: '', time_to_take: '' });
  const [editSchedSubmitting, setEditSchedSubmitting] = useState(false);

  // Form state - Log
  const [logForm, setLogForm] = useState({ schedule_id: '', scheduled_date: getTodayISO(), status: 'Taken' });
  const [logSubmitting, setLogSubmitting] = useState(false);

  // Stats Filter state
  const [statsRange, setStatsRange] = useState({
    start_date: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end_date: getTodayISO()
  });
  const [statsLoading, setStatsLoading] = useState(false);

  // Delete Confirm Modal state
  const [deleteConfirm, setDeleteConfirm] = useState(null); // { type: 'med' | 'sched', id: number, name: string }

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  useEffect(() => {
    loadAllData();
  }, []);

  const loadAllData = async () => {
    setLoading(true);
    setError(false);
    try {
      const [medsData, schedsData, logsData, statsData] = await Promise.allSettled([
        medicationService.getAll(),
        scheduleService.getAll(),
        logService.getAll(),
        statsService.getCompliance(statsRange.start_date, statsRange.end_date),
      ]);

      let hasError = false;

      if (medsData.status === 'fulfilled') setMedications(medsData.value);
      else hasError = true;

      if (schedsData.status === 'fulfilled') setSchedules(schedsData.value);
      else hasError = true;

      if (logsData.status === 'fulfilled') setLogs(logsData.value);
      else hasError = true;

      if (statsData.status === 'fulfilled') setStats(statsData.value);
      else hasError = true;

      if (hasError) setError(true);
    } catch (err) {
      toast.error('Không thể tải dữ liệu từ máy chủ.');
      setError(true);
    } finally {
      setLoading(false);
    }
  };

  // Date formatter
  const formatDateFriendly = (dateStr) => {
    if (!dateStr) return 'N/A';
    try {
      const [y, m, d] = dateStr.split('T')[0].split('-');
      return `${d}/${m}/${y}`;
    } catch (e) {
      return dateStr;
    }
  };

  // Helper mappings
  const getMedicationName = (medicationId) => {
    const med = medications.find((m) => m.id === medicationId);
    return med ? med.name : `Thuốc ID: ${medicationId}`;
  };

  const getScheduleDetails = (scheduleId) => {
    const sched = schedules.find((s) => s.id === scheduleId);
    if (!sched) return `Lịch ID: ${scheduleId}`;
    return `${getMedicationName(sched.medication_id)} (Lúc ${sched.time_to_take})`;
  };

  // ===== CRUD: Medication =====
  const handleCreateMedication = async (e) => {
    e.preventDefault();
    if (!medForm.name || !medForm.form || !medForm.dosage || medForm.stock === '') {
      toast.error('Vui lòng điền đầy đủ thông tin thuốc.');
      return;
    }
    if (medForm.start_date && medForm.end_date && medForm.start_date > medForm.end_date) {
      toast.error('Ngày bắt đầu đợt điều trị không được sau ngày kết thúc.');
      return;
    }

    setMedSubmitting(true);
    try {
      await medicationService.create({
        name: medForm.name.trim(),
        form: medForm.form.trim(),
        dosage: medForm.dosage.trim(),
        stock: Number(medForm.stock),
        start_date: medForm.start_date,
        end_date: medForm.end_date,
      });
      toast.success('Thuốc mới đã được thêm thành công!');
      setMedForm({ name: '', form: '', dosage: '', stock: '', start_date: getTodayISO(), end_date: getFutureISO(30) });
      const updated = await medicationService.getAll();
      setMedications(updated);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Lưu thuốc thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setMedSubmitting(false);
    }
  };

  const handleOpenEditMed = (med) => {
    setEditingMed(med);
    setEditMedForm({
      id: med.id,
      name: med.name,
      form: med.form,
      dosage: med.dosage,
      stock: med.stock,
      start_date: med.start_date ? med.start_date.split('T')[0] : getTodayISO(),
      end_date: med.end_date ? med.end_date.split('T')[0] : getFutureISO(30),
    });
  };

  const handleUpdateMedication = async (e) => {
    e.preventDefault();
    if (editMedForm.start_date && editMedForm.end_date && editMedForm.start_date > editMedForm.end_date) {
      toast.error('Ngày bắt đầu đợt điều trị không được sau ngày kết thúc.');
      return;
    }

    setEditMedSubmitting(true);
    try {
      await medicationService.update(editMedForm.id, {
        name: editMedForm.name.trim(),
        form: editMedForm.form.trim(),
        dosage: editMedForm.dosage.trim(),
        stock: Number(editMedForm.stock),
        start_date: editMedForm.start_date,
        end_date: editMedForm.end_date,
      });
      toast.success('Cập nhật thông tin thuốc thành công!');
      setEditingMed(null);
      const updated = await medicationService.getAll();
      setMedications(updated);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Cập nhật thuốc thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setEditMedSubmitting(false);
    }
  };

  const handleDeleteMedicationConfirm = async () => {
    if (!deleteConfirm || deleteConfirm.type !== 'med') return;
    try {
      await medicationService.delete(deleteConfirm.id);
      toast.success('Đã xóa thuốc thành công.');
      setMedications((prev) => prev.filter((m) => m.id !== deleteConfirm.id));
      setDeleteConfirm(null);
      // Refresh dependencies
      loadAllData();
    } catch (err) {
      toast.error('Xóa thuốc thất bại.');
    }
  };

  // ===== CRUD: Schedule =====
  const handleCreateSchedule = async (e) => {
    e.preventDefault();
    setSchedSubmitting(true);
    try {
      await scheduleService.create({
        medication_id: Number(schedForm.medication_id),
        frequency: schedForm.frequency.trim(),
        time_to_take: schedForm.time_to_take.trim(),
      });
      toast.success('Lịch uống đã được tạo!');
      setSchedForm({ medication_id: '', frequency: '', time_to_take: '' });
      const updated = await scheduleService.getAll();
      setSchedules(updated);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Tạo lịch thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setSchedSubmitting(false);
    }
  };

  const handleOpenEditSched = (sched) => {
    setEditingSched(sched);
    setEditSchedForm({
      id: sched.id,
      medication_id: sched.medication_id,
      frequency: sched.frequency,
      time_to_take: sched.time_to_take,
    });
  };

  const handleUpdateSchedule = async (e) => {
    e.preventDefault();
    setEditSchedSubmitting(true);
    try {
      await scheduleService.update(editSchedForm.id, {
        medication_id: Number(editSchedForm.medication_id),
        frequency: editSchedForm.frequency.trim(),
        time_to_take: editSchedForm.time_to_take.trim(),
      });
      toast.success('Cập nhật lịch uống thành công!');
      setEditingSched(null);
      const updated = await scheduleService.getAll();
      setSchedules(updated);
    } catch (err) {
      const msg = err.response?.data?.detail || 'Cập nhật lịch thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setEditSchedSubmitting(false);
    }
  };

  const handleDeleteScheduleConfirm = async () => {
    if (!deleteConfirm || deleteConfirm.type !== 'sched') return;
    try {
      await scheduleService.delete(deleteConfirm.id);
      toast.success('Đã xóa lịch uống.');
      setSchedules((prev) => prev.filter((s) => s.id !== deleteConfirm.id));
      setDeleteConfirm(null);
      loadAllData();
    } catch (err) {
      toast.error('Xóa lịch uống thất bại.');
    }
  };

  // ===== CRUD: Log & Late Intake =====
  const handleCreateLog = async (e) => {
    e.preventDefault();
    setLogSubmitting(true);
    try {
      await logService.create({
        schedule_id: Number(logForm.schedule_id),
        scheduled_date: logForm.scheduled_date || getTodayISO(),
        status: logForm.status,
      });
      toast.success('Nhật ký uống thuốc đã được ghi nhận!');
      setLogForm({ schedule_id: '', scheduled_date: getTodayISO(), status: 'Taken' });
      loadAllData();
    } catch (err) {
      const msg = err.response?.data?.detail || 'Ghi nhật ký thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setLogSubmitting(false);
    }
  };

  // Action uống bù (Late Intake: MISSED -> TAKEN)
  const handleLateIntake = async (logItem) => {
    try {
      await logService.create({
        schedule_id: logItem.schedule_id,
        scheduled_date: logItem.scheduled_date ? logItem.scheduled_date.split('T')[0] : getTodayISO(),
        status: 'Taken',
      });
      toast.success('Đã ghi nhận uống bù thành công!');
      loadAllData();
    } catch (err) {
      const msg = err.response?.data?.detail || 'Uống bù thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    }
  };

  // ===== Stats Filter =====
  const handleFilterStats = async (e) => {
    e.preventDefault();
    if (statsRange.start_date && statsRange.end_date && statsRange.start_date > statsRange.end_date) {
      toast.error('Ngày bắt đầu không được sau ngày kết thúc.');
      return;
    }
    setStatsLoading(true);
    try {
      const res = await statsService.getCompliance(statsRange.start_date, statsRange.end_date);
      setStats(res);
      toast.success('Đã cập nhật thống kê tuân thủ.');
    } catch (err) {
      toast.error('Không thể lấy thống kê.');
    } finally {
      setStatsLoading(false);
    }
  };

  // Nav items
  const navItems = [
    { id: 'overview', label: 'Tổng quan', icon: LayoutDashboard },
    { id: 'medications', label: 'Thuốc', icon: Pill },
    { id: 'schedules', label: 'Lịch uống', icon: CalendarClock },
    { id: 'logs', label: 'Nhật ký & Uống bù', icon: ClipboardList },
    { id: 'stats', label: 'Thống kê tuân thủ', icon: BarChart3 },
  ];

  const viewTitles = {
    overview: 'Tổng quan hệ thống',
    medications: 'Quản lý danh mục & Đợt điều trị thuốc',
    schedules: 'Quản lý lịch uống thuốc',
    logs: 'Nhật ký uống thuốc & Uống bù',
    stats: 'Báo cáo thống kê tuân thủ (Compliance)',
  };

  // Status Badge Renderer
  const renderStatusBadge = (status) => {
    switch (status) {
      case 'Taken':
        return <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-emerald-500/15 text-emerald-400 font-medium text-xs border border-emerald-500/30"><CheckCircle2 className="w-3.5 h-3.5" /> Đã uống</span>;
      case 'Skipped':
        return <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-amber-500/15 text-amber-400 font-medium text-xs border border-amber-500/30"><AlertTriangle className="w-3.5 h-3.5" /> Bỏ qua</span>;
      case 'Snoozed':
        return <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-purple-500/15 text-purple-400 font-medium text-xs border border-purple-500/30"><Clock className="w-3.5 h-3.5" /> Tạm hoãn</span>;
      case 'Missed':
        return <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-rose-500/15 text-rose-400 font-medium text-xs border border-rose-500/30"><AlertCircle className="w-3.5 h-3.5" /> Quên uống</span>;
      default:
        return <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-slate-500/15 text-slate-400 font-medium text-xs border border-slate-500/30">Chưa uống</span>;
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#07111f] flex flex-col items-center justify-center text-slate-200">
        <Loader2 className="animate-spin h-10 w-10 text-indigo-500 mb-3" />
        <p className="text-slate-400 text-sm">Đang nạp dữ liệu hệ thống MediSafe...</p>
      </div>
    );
  }

  if (error && medications.length === 0 && schedules.length === 0) {
    return (
      <div className="min-h-screen bg-[#07111f] flex flex-col items-center justify-center text-slate-200 p-4">
        <div className="text-red-400 mb-4 p-4 rounded-full bg-red-500/10">
          <AlertCircle className="h-12 w-12" />
        </div>
        <h2 className="text-2xl font-bold mb-2">Lỗi kết nối máy chủ</h2>
        <p className="text-slate-400 mb-6 text-center max-w-md">
          Không thể lấy dữ liệu từ máy chủ. Vui lòng kiểm tra kết nối mạng hoặc phiên đăng nhập.
        </p>
        <button
          onClick={loadAllData}
          className="px-6 py-3 rounded-full bg-indigo-600 hover:bg-indigo-500 transition-colors flex items-center gap-2 cursor-pointer border-none text-white font-medium"
        >
          <RefreshCw className="h-4 w-4" /> Thử lại
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#07111f] text-slate-200 flex" style={{ fontFamily: "'Inter', sans-serif" }}>
      <Toaster position="top-right" />

      {/* Sidebar */}
      <aside className="w-64 bg-[rgba(8,15,28,0.95)] border-r border-white/8 p-6 flex flex-col max-md:hidden">
        <div className="flex items-center gap-3 mb-7">
          <div className="text-2xl p-2.5 rounded-xl bg-gradient-to-br from-indigo-600 to-purple-700 shadow-md">💊</div>
          <div>
            <h1 className="text-lg font-bold m-0 tracking-wide">MediSafe</h1>
            <p className="text-slate-400 text-xs m-0">Adherence Care</p>
          </div>
        </div>
        <nav className="flex flex-col gap-2 flex-1">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setActiveView(item.id)}
              className={`flex items-center gap-3 text-left px-3.5 py-3 rounded-xl border-none cursor-pointer font-medium text-sm transition-all duration-200 ${
                activeView === item.id
                  ? 'bg-indigo-600/25 text-white border-l-4 border-indigo-500'
                  : 'bg-transparent text-slate-400 hover:bg-indigo-600/10 hover:text-slate-200'
              }`}
            >
              <item.icon className="h-5 w-5" />
              {item.label}
            </button>
          ))}
        </nav>
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 text-left px-3.5 py-3 rounded-xl border-none cursor-pointer bg-transparent text-rose-400 hover:bg-rose-500/10 transition-all duration-200 mt-4 text-sm font-medium"
        >
          <LogOut className="h-5 w-5" />
          Đăng xuất
        </button>
      </aside>

      {/* Mobile Nav */}
      <div className="hidden max-md:flex fixed bottom-0 left-0 right-0 bg-[rgba(8,15,28,0.98)] border-t border-white/8 z-50">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveView(item.id)}
            className={`flex-1 flex flex-col items-center py-2.5 border-none cursor-pointer text-[11px] ${
              activeView === item.id ? 'text-indigo-400 font-bold' : 'text-slate-400'
            } bg-transparent`}
          >
            <item.icon className="h-5 w-5 mb-1" />
            {item.label}
          </button>
        ))}
      </div>

      {/* Main Panel */}
      <main className="flex-1 p-6 overflow-auto max-md:pb-24">
        {/* Topbar */}
        <header className="flex justify-between items-center mb-6 border-b border-white/8 pb-4">
          <div>
            <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs font-semibold m-0 mb-1">System Status</p>
            <h2 className="text-xl font-bold m-0">{viewTitles[activeView]}</h2>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={loadAllData}
              className="p-2 rounded-xl bg-white/5 hover:bg-white/10 text-slate-300 transition-colors border-none cursor-pointer flex items-center gap-1.5 text-xs"
              title="Làm mới dữ liệu"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              <span className="max-sm:hidden">Refresh</span>
            </button>
            <div className="px-3 py-1.5 rounded-full bg-emerald-400/14 text-emerald-400 text-xs font-medium border border-emerald-500/20">
              ● API Online
            </div>
            <button
              onClick={handleLogout}
              className="md:hidden flex items-center gap-2 p-2 rounded-xl bg-rose-500/14 text-rose-400 border-none cursor-pointer"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </header>

        {/* ========== OVERVIEW ========== */}
        {activeView === 'overview' && (
          <div className="space-y-5">
            {/* Hero Card */}
            <div className="bg-gradient-to-br from-[#0f172a] to-[#1e1b4b] border border-indigo-500/20 rounded-2xl p-6 shadow-xl flex justify-between items-center gap-5 max-md:flex-col max-md:items-start">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs font-semibold m-0 mb-1">Medication Care Management</p>
                <h3 className="text-xl font-bold my-1.5 text-white">Theo dõi đợt điều trị & Quản lý tuân thủ uống thuốc</h3>
                <p className="text-slate-300 text-sm m-0 max-w-xl">
                  Hệ thống hỗ trợ đợt điều trị (Treatment Period), tự động phát hiện ca quên uống (Missed Dose 60m), cho phép uống bù và báo cáo tỷ lệ tuân thủ chính xác.
                </p>
              </div>
              <button
                onClick={() => setActiveView('medications')}
                className="border-none px-5 py-3 rounded-full bg-indigo-600 hover:bg-indigo-500 text-white cursor-pointer whitespace-nowrap flex items-center gap-2 font-medium shadow-lg hover:shadow-indigo-500/25 transition-all text-sm"
              >
                <Plus className="h-4 w-4" /> Quản lý đợt thuốc
              </button>
            </div>

            {/* Stats Grid */}
            <div className="grid gap-4 grid-cols-4 max-md:grid-cols-2 max-sm:grid-cols-1">
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-slate-400 text-xs uppercase tracking-wider">Tổng loại thuốc</span>
                  <Pill className="h-4 w-4 text-indigo-400" />
                </div>
                <h3 className="text-3xl font-bold text-white m-0">{medications.length}</h3>
              </div>
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-slate-400 text-xs uppercase tracking-wider">Lịch uống thuốc</span>
                  <CalendarClock className="h-4 w-4 text-purple-400" />
                </div>
                <h3 className="text-3xl font-bold text-white m-0">{schedules.length}</h3>
              </div>
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-slate-400 text-xs uppercase tracking-wider">Tỷ lệ tuân thủ</span>
                  <BarChart3 className="h-4 w-4 text-emerald-400" />
                </div>
                <h3 className="text-3xl font-bold text-emerald-400 m-0">{stats.taken_percentage}%</h3>
              </div>
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-slate-400 text-xs uppercase tracking-wider">Lịch sử ghi nhận</span>
                  <ClipboardList className="h-4 w-4 text-blue-400" />
                </div>
                <h3 className="text-3xl font-bold text-white m-0">{logs.length}</h3>
              </div>
            </div>

            {/* Quick Actions & Recent Activity */}
            <div className="grid gap-5 grid-cols-2 max-md:grid-cols-1">
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <h4 className="text-base font-bold text-white mb-3 m-0 flex items-center gap-2">
                  <Clock className="w-4 h-4 text-indigo-400" /> Các lịch uống trong ngày
                </h4>
                {schedules.length === 0 ? (
                  <p className="text-slate-400 text-sm">Chưa có lịch uống nào được thiết lập.</p>
                ) : (
                  <div className="space-y-2.5">
                    {schedules.slice(0, 4).map((s) => (
                      <div key={s.id} className="p-3 rounded-xl bg-white/3 border border-white/5 flex justify-between items-center text-xs">
                        <div>
                          <strong className="text-slate-200 text-sm">{getMedicationName(s.medication_id)}</strong>
                          <span className="text-slate-400 block mt-0.5">Tần suất: {s.frequency}</span>
                        </div>
                        <span className="px-2.5 py-1 rounded-lg bg-indigo-500/20 text-indigo-300 font-mono text-xs">
                          {s.time_to_take}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <h4 className="text-base font-bold text-white mb-3 m-0 flex items-center gap-2">
                  <ClipboardList className="w-4 h-4 text-emerald-400" /> Nhật ký mới nhất
                </h4>
                {logs.length === 0 ? (
                  <p className="text-slate-400 text-sm">Chưa có nhật ký ghi nhận.</p>
                ) : (
                  <div className="space-y-2.5">
                    {logs.slice(0, 4).map((log) => (
                      <div key={log.id} className="p-3 rounded-xl bg-white/3 border border-white/5 flex justify-between items-center text-xs">
                        <div>
                          <span className="text-slate-200 font-medium">{getScheduleDetails(log.schedule_id)}</span>
                          <span className="text-slate-400 block mt-0.5">Ngày: {formatDateFriendly(log.scheduled_date)}</span>
                        </div>
                        {renderStatusBadge(log.status)}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* ========== MEDICATIONS (TASK 05.1 & 05.2) ========== */}
        {activeView === 'medications' && (
          <div className="space-y-5">
            <div className="flex justify-between items-center">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs font-semibold m-0 mb-1">Task 05.1 & 05.2</p>
                <h3 className="text-lg font-bold text-white m-0">Danh mục thuốc & Đợt điều trị (Treatment Period)</h3>
              </div>
            </div>

            {/* Form Thêm Thuốc */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
              <h4 className="text-sm font-bold text-indigo-300 uppercase tracking-wider mb-3 m-0 flex items-center gap-2">
                <Plus className="w-4 h-4" /> Thêm loại thuốc mới
              </h4>
              <form onSubmit={handleCreateMedication} className="space-y-4">
                <div className="grid gap-3 grid-cols-4 max-md:grid-cols-2 max-sm:grid-cols-1">
                  <div>
                    <label className="block text-slate-400 text-xs mb-1">Tên thuốc *</label>
                    <input
                      type="text"
                      placeholder="Ví dụ: Panadol Extra"
                      value={medForm.name}
                      onChange={(e) => setMedForm({ ...medForm, name: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-xs mb-1">Dạng bào chế *</label>
                    <input
                      type="text"
                      placeholder="Ví dụ: Viên nén, Siro..."
                      value={medForm.form}
                      onChange={(e) => setMedForm({ ...medForm, form: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-xs mb-1">Liều lượng *</label>
                    <input
                      type="text"
                      placeholder="Ví dụ: 500mg, 2 viên"
                      value={medForm.dosage}
                      onChange={(e) => setMedForm({ ...medForm, dosage: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-xs mb-1">Số lượng tồn kho *</label>
                    <input
                      type="number"
                      placeholder="Ví dụ: 30"
                      min="0"
                      step="0.1"
                      value={medForm.stock}
                      onChange={(e) => setMedForm({ ...medForm, stock: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                </div>

                {/* Treatment Period Inputs */}
                <div className="grid gap-3 grid-cols-3 max-md:grid-cols-1 items-end pt-1 border-t border-white/5">
                  <div>
                    <label className="block text-slate-400 text-xs mb-1 flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5 text-emerald-400" /> Ngày bắt đầu đợt điều trị *
                    </label>
                    <input
                      type="date"
                      value={medForm.start_date}
                      onChange={(e) => setMedForm({ ...medForm, start_date: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-xs mb-1 flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5 text-rose-400" /> Ngày kết thúc đợt điều trị (Inclusive) *
                    </label>
                    <input
                      type="date"
                      value={medForm.end_date}
                      onChange={(e) => setMedForm({ ...medForm, end_date: e.target.value })}
                      className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                  <div>
                    <button
                      type="submit"
                      disabled={medSubmitting}
                      className="w-full border-none py-2.5 px-4 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-700 hover:from-indigo-500 hover:to-purple-600 text-white cursor-pointer font-medium text-sm disabled:opacity-50 flex items-center justify-center gap-2 shadow-md"
                    >
                      {medSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : <><Plus className="h-4 w-4" /> Lưu thông tin thuốc</>}
                    </button>
                  </div>
                </div>
              </form>
            </div>

            {/* Danh sách thuốc */}
            <div className="space-y-3">
              <h4 className="text-sm font-bold text-slate-300 uppercase tracking-wider m-0">Danh sách thuốc hiện có ({medications.length})</h4>
              {medications.length === 0 ? (
                <div className="p-6 rounded-2xl bg-[#0f172a] border border-white/8 text-center text-slate-400 text-sm">
                  Chưa có loại thuốc nào trong hệ thống. Vui lòng thêm loại thuốc đầu tiên ở trên.
                </div>
              ) : (
                <div className="grid gap-3 grid-cols-2 max-md:grid-cols-1">
                  {medications.map((med) => (
                    <div key={med.id} className="p-4 rounded-2xl bg-[#0f172a] border border-white/8 hover:border-indigo-500/30 transition-all flex flex-col justify-between space-y-3">
                      <div>
                        <div className="flex justify-between items-start mb-2">
                          <h4 className="font-bold text-white text-base m-0 flex items-center gap-2">
                            <Pill className="w-4 h-4 text-indigo-400" /> {med.name}
                          </h4>
                          <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${med.stock > 5 ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30' : 'bg-rose-500/15 text-rose-400 border border-rose-500/30'}`}>
                            Kho: {med.stock} {med.form}
                          </span>
                        </div>
                        <p className="text-slate-400 text-xs m-0 mb-2">Dạng bào chế: <span className="text-slate-200">{med.form}</span> • Liều lượng: <span className="text-slate-200">{med.dosage}</span></p>
                        
                        {/* Treatment Period Badge */}
                        <div className="p-2.5 rounded-xl bg-white/4 border border-white/5 text-xs flex items-center gap-2 text-slate-300">
                          <Calendar className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0" />
                          <span>Đợt điều trị: <strong className="text-emerald-300">{formatDateFriendly(med.start_date)}</strong> → <strong className="text-rose-300">{formatDateFriendly(med.end_date)}</strong></span>
                        </div>
                      </div>

                      {/* Edit & Delete Action Buttons */}
                      <div className="flex gap-2 pt-2 border-t border-white/5 justify-end">
                        <button
                          onClick={() => handleOpenEditMed(med)}
                          className="px-3 py-1.5 rounded-lg bg-indigo-600/20 text-indigo-300 hover:bg-indigo-600/40 border border-indigo-500/30 text-xs font-medium cursor-pointer flex items-center gap-1.5 transition-all"
                        >
                          <Edit className="w-3.5 h-3.5" /> Sửa
                        </button>
                        <button
                          onClick={() => setDeleteConfirm({ type: 'med', id: med.id, name: med.name })}
                          className="px-3 py-1.5 rounded-lg bg-rose-500/20 text-rose-300 hover:bg-rose-500/40 border border-rose-500/30 text-xs font-medium cursor-pointer flex items-center gap-1.5 transition-all"
                        >
                          <Trash2 className="w-3.5 h-3.5" /> Xóa
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ========== SCHEDULES (TASK 05.3) ========== */}
        {activeView === 'schedules' && (
          <div className="space-y-5">
            <div className="flex justify-between items-center">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs font-semibold m-0 mb-1">Task 05.3</p>
                <h3 className="text-lg font-bold text-white m-0">Quản lý lịch uống thuốc (Schedule Edit & Delete)</h3>
              </div>
            </div>

            {/* Form Thêm Lịch */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
              <h4 className="text-sm font-bold text-purple-300 uppercase tracking-wider mb-3 m-0 flex items-center gap-2">
                <Plus className="w-4 h-4" /> Tạo lịch uống thuốc mới
              </h4>
              <form onSubmit={handleCreateSchedule} className="grid gap-3 grid-cols-4 max-md:grid-cols-1 items-end">
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Thuốc cần uống *</label>
                  <select
                    value={schedForm.medication_id}
                    onChange={(e) => setSchedForm({ ...schedForm, medication_id: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-purple-500"
                    required
                  >
                    <option value="">-- Chọn loại thuốc --</option>
                    {medications.map((med) => (
                      <option key={med.id} value={med.id}>
                        {med.name} ({med.dosage}) - Còn {med.stock} {med.form}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Tần suất *</label>
                  <input
                    type="text"
                    placeholder="Ví dụ: Mỗi ngày, 2 lần/ngày..."
                    value={schedForm.frequency}
                    onChange={(e) => setSchedForm({ ...schedForm, frequency: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm placeholder-slate-500 focus:outline-none focus:border-purple-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Giờ uống quy định (HH:MM) *</label>
                  <input
                    type="text"
                    placeholder="Ví dụ: 08:00"
                    pattern="^([01]\d|2[0-3]):([0-5]\d)$"
                    title="Nhập đúng định dạng HH:MM từ 00:00 đến 23:59"
                    value={schedForm.time_to_take}
                    onChange={(e) => setSchedForm({ ...schedForm, time_to_take: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm placeholder-slate-500 focus:outline-none focus:border-purple-500 font-mono"
                    required
                  />
                </div>
                <div>
                  <button
                    type="submit"
                    disabled={schedSubmitting}
                    className="w-full border-none py-2.5 px-4 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-700 hover:from-purple-500 hover:to-indigo-600 text-white cursor-pointer font-medium text-sm disabled:opacity-50 flex items-center justify-center gap-2 shadow-md"
                  >
                    {schedSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : <><Plus className="h-4 w-4" /> Lưu lịch uống</>}
                  </button>
                </div>
              </form>
            </div>

            {/* Danh sách Lịch */}
            <div className="space-y-3">
              <h4 className="text-sm font-bold text-slate-300 uppercase tracking-wider m-0">Lịch uống đã thiết lập ({schedules.length})</h4>
              {schedules.length === 0 ? (
                <div className="p-6 rounded-2xl bg-[#0f172a] border border-white/8 text-center text-slate-400 text-sm">
                  Chưa có lịch uống nào. Vui lòng thêm lịch mới ở trên.
                </div>
              ) : (
                <div className="grid gap-3 grid-cols-2 max-md:grid-cols-1">
                  {schedules.map((item) => (
                    <div key={item.id} className="p-4 rounded-2xl bg-[#0f172a] border border-white/8 hover:border-purple-500/30 transition-all flex justify-between items-center">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="px-2.5 py-0.5 rounded-md bg-purple-500/20 text-purple-300 font-mono text-sm font-bold border border-purple-500/30">
                            ⏰ {item.time_to_take}
                          </span>
                          <h4 className="font-bold text-white text-base m-0">{getMedicationName(item.medication_id)}</h4>
                        </div>
                        <p className="text-slate-400 text-xs m-0">Tần suất uống: <span className="text-slate-200">{item.frequency}</span></p>
                      </div>

                      <div className="flex gap-2">
                        <button
                          onClick={() => handleOpenEditSched(item)}
                          className="p-2 rounded-lg bg-indigo-600/20 text-indigo-300 hover:bg-indigo-600/40 border border-indigo-500/30 text-xs cursor-pointer transition-all"
                          title="Sửa lịch"
                        >
                          <Edit className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => setDeleteConfirm({ type: 'sched', id: item.id, name: `Lịch ${item.time_to_take} - ${getMedicationName(item.medication_id)}` })}
                          className="p-2 rounded-lg bg-rose-500/20 text-rose-300 hover:bg-rose-500/40 border border-rose-500/30 text-xs cursor-pointer transition-all"
                          title="Xóa lịch"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ========== LOGS & LATE INTAKE (TASK 05.4) ========== */}
        {activeView === 'logs' && (
          <div className="space-y-5">
            <div className="flex justify-between items-center">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs font-semibold m-0 mb-1">Task 05.4</p>
                <h3 className="text-lg font-bold text-white m-0">Nhật ký uống thuốc & Uống bù (MISSED → TAKEN)</h3>
              </div>
            </div>

            {/* Form Ghi Nhận Nhật Ký Thủ Công */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
              <h4 className="text-sm font-bold text-emerald-300 uppercase tracking-wider mb-3 m-0 flex items-center gap-2">
                <Plus className="w-4 h-4" /> Ghi nhận ca uống thuốc
              </h4>
              <form onSubmit={handleCreateLog} className="grid gap-3 grid-cols-4 max-md:grid-cols-1 items-end">
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Chọn lịch uống *</label>
                  <select
                    value={logForm.schedule_id}
                    onChange={(e) => setLogForm({ ...logForm, schedule_id: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-emerald-500"
                    required
                  >
                    <option value="">-- Chọn lịch uống --</option>
                    {schedules.map((sched) => (
                      <option key={sched.id} value={sched.id}>
                        {getMedicationName(sched.medication_id)} - {sched.time_to_take} ({sched.frequency})
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Ngày uống thuốc *</label>
                  <input
                    type="date"
                    value={logForm.scheduled_date}
                    onChange={(e) => setLogForm({ ...logForm, scheduled_date: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-emerald-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Trạng thái hành động *</label>
                  <select
                    value={logForm.status}
                    onChange={(e) => setLogForm({ ...logForm, status: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-emerald-500"
                  >
                    <option value="Taken">Đã uống (Taken)</option>
                    <option value="Skipped">Bỏ qua (Skipped)</option>
                    <option value="Snoozed">Tạm hoãn (Snoozed)</option>
                    <option value="Missed">Quên uống (Missed)</option>
                  </select>
                </div>
                <div>
                  <button
                    type="submit"
                    disabled={logSubmitting}
                    className="w-full border-none py-2.5 px-4 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-700 hover:from-emerald-500 hover:to-teal-600 text-white cursor-pointer font-medium text-sm disabled:opacity-50 flex items-center justify-center gap-2 shadow-md"
                  >
                    {logSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : <><Plus className="h-4 w-4" /> Ghi nhật ký</>}
                  </button>
                </div>
              </form>
            </div>

            {/* Danh sách nhật ký & Nút Uống bù cho MISSED */}
            <div className="space-y-3">
              <h4 className="text-sm font-bold text-slate-300 uppercase tracking-wider m-0">Lịch sử nhật ký ({logs.length})</h4>
              {logs.length === 0 ? (
                <div className="p-6 rounded-2xl bg-[#0f172a] border border-white/8 text-center text-slate-400 text-sm">
                  Chưa có bản ghi nhật ký nào.
                </div>
              ) : (
                <div className="space-y-2.5">
                  {logs.map((item) => (
                    <div key={item.id} className="p-4 rounded-2xl bg-[#0f172a] border border-white/8 flex justify-between items-center max-sm:flex-col max-sm:items-start max-sm:gap-3">
                      <div>
                        <div className="flex items-center gap-3 mb-1">
                          {renderStatusBadge(item.status)}
                          <strong className="text-white text-sm">{getScheduleDetails(item.schedule_id)}</strong>
                        </div>
                        <p className="text-slate-400 text-xs m-0">
                          Ngày theo lịch: <span className="text-slate-200 font-medium">{formatDateFriendly(item.scheduled_date)}</span> • Cập nhật lúc: {new Date(item.timestamp).toLocaleString('vi-VN')}
                        </p>
                      </div>

                      {/* Nút Uống bù (Late Intake: MISSED -> TAKEN hoặc SNOOZED -> TAKEN) */}
                      {(item.status === 'Missed' || item.status === 'Snoozed') && (
                        <button
                          onClick={() => handleLateIntake(item)}
                          className="px-4 py-2 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-medium text-xs border-none cursor-pointer flex items-center gap-1.5 shadow-md whitespace-nowrap"
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" /> Uống bù ngay (TAKEN)
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ========== STATS (TASK 05.5) ========== */}
        {activeView === 'stats' && (
          <div className="space-y-5">
            <div className="flex justify-between items-center">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs font-semibold m-0 mb-1">Task 05.5</p>
                <h3 className="text-lg font-bold text-white m-0">Thống kê tuân thủ (Compliance Analytics)</h3>
              </div>
            </div>

            {/* Filter Date Range */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
              <h4 className="text-sm font-bold text-emerald-300 uppercase tracking-wider mb-3 m-0 flex items-center gap-2">
                <Calendar className="w-4 h-4" /> Lọc khoảng thời gian thống kê (Analytics Period)
              </h4>
              <form onSubmit={handleFilterStats} className="grid gap-3 grid-cols-3 max-md:grid-cols-1 items-end">
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Từ ngày (From Date)</label>
                  <input
                    type="date"
                    value={statsRange.start_date}
                    onChange={(e) => setStatsRange({ ...statsRange, start_date: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-emerald-500"
                  />
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Đến ngày (To Date)</label>
                  <input
                    type="date"
                    value={statsRange.end_date}
                    onChange={(e) => setStatsRange({ ...statsRange, end_date: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-emerald-500"
                  />
                </div>
                <div>
                  <button
                    type="submit"
                    disabled={statsLoading}
                    className="w-full border-none py-2.5 px-4 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-700 hover:from-emerald-500 hover:to-teal-600 text-white cursor-pointer font-medium text-sm disabled:opacity-50 flex items-center justify-center gap-2 shadow-md"
                  >
                    {statsLoading ? <Loader2 className="animate-spin h-4 w-4" /> : <><BarChart3 className="h-4 w-4" /> Áp dụng bộ lọc</>}
                  </button>
                </div>
              </form>
            </div>

            {/* Stats Dashboard Result */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-6 shadow-lg space-y-6">
              <div className="flex justify-between items-center border-b border-white/8 pb-4">
                <div>
                  <h4 className="font-bold text-white text-base m-0">Tỷ lệ tuân thủ điều trị (Adherence Rate)</h4>
                  <p className="text-slate-400 text-xs m-0 mt-0.5">
                    Dựa trên tổng số liều kỳ vọng (Expected Doses = Taken + Skipped + Missed). Loại trừ liều tương lai & active pending.
                  </p>
                </div>
                <div className="text-right">
                  <span className={`text-3xl font-extrabold ${stats.taken_percentage >= 80 ? 'text-emerald-400' : stats.taken_percentage >= 50 ? 'text-amber-400' : 'text-rose-400'}`}>
                    {stats.taken_percentage}%
                  </span>
                  <span className="block text-slate-400 text-xs">Điểm tuân thủ</span>
                </div>
              </div>

              {/* Progress Bars */}
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between py-1 text-sm font-medium">
                    <span className="text-emerald-400 flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4" /> Đã uống (Taken)</span>
                    <span className="text-white font-bold">{stats.taken_percentage}%</span>
                  </div>
                  <div className="h-3 bg-white/8 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all duration-500"
                      style={{ width: `${stats.taken_percentage}%` }}
                    />
                  </div>
                </div>

                <div>
                  <div className="flex justify-between py-1 text-sm font-medium">
                    <span className="text-amber-400 flex items-center gap-1.5"><AlertTriangle className="w-4 h-4" /> Bỏ qua (Skipped)</span>
                    <span className="text-white font-bold">{stats.skipped_percentage}%</span>
                  </div>
                  <div className="h-3 bg-white/8 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-amber-500 to-orange-400 rounded-full transition-all duration-500"
                      style={{ width: `${stats.skipped_percentage}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* ========== MODAL: EDIT MEDICATION ========== */}
      {editingMed && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#0f172a] border border-white/10 rounded-2xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex justify-between items-center border-b border-white/8 pb-3">
              <h3 className="font-bold text-white text-lg m-0 flex items-center gap-2">
                <Edit className="w-5 h-5 text-indigo-400" /> Chỉnh sửa thông tin thuốc
              </h3>
              <button onClick={() => setEditingMed(null)} className="text-slate-400 hover:text-white bg-transparent border-none cursor-pointer">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleUpdateMedication} className="space-y-3">
              <div>
                <label className="block text-slate-400 text-xs mb-1">Tên thuốc *</label>
                <input
                  type="text"
                  value={editMedForm.name}
                  onChange={(e) => setEditMedForm({ ...editMedForm, name: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Dạng bào chế *</label>
                  <input
                    type="text"
                    value={editMedForm.form}
                    onChange={(e) => setEditMedForm({ ...editMedForm, form: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Liều lượng *</label>
                  <input
                    type="text"
                    value={editMedForm.dosage}
                    onChange={(e) => setEditMedForm({ ...editMedForm, dosage: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>
              <div>
                <label className="block text-slate-400 text-xs mb-1">Số lượng tồn kho *</label>
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={editMedForm.stock}
                  onChange={(e) => setEditMedForm({ ...editMedForm, stock: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Ngày bắt đầu *</label>
                  <input
                    type="date"
                    value={editMedForm.start_date}
                    onChange={(e) => setEditMedForm({ ...editMedForm, start_date: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-400 text-xs mb-1">Ngày kết thúc *</label>
                  <input
                    type="date"
                    value={editMedForm.end_date}
                    onChange={(e) => setEditMedForm({ ...editMedForm, end_date: e.target.value })}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>
              <div className="flex justify-end gap-3 pt-3 border-t border-white/8">
                <button type="button" onClick={() => setEditingMed(null)} className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-slate-300 text-sm font-medium border-none cursor-pointer">Hủy</button>
                <button type="submit" disabled={editMedSubmitting} className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium border-none cursor-pointer flex items-center gap-2">
                  {editMedSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : 'Cập nhật'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========== MODAL: EDIT SCHEDULE ========== */}
      {editingSched && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#0f172a] border border-white/10 rounded-2xl max-w-lg w-full p-6 shadow-2xl space-y-4">
            <div className="flex justify-between items-center border-b border-white/8 pb-3">
              <h3 className="font-bold text-white text-lg m-0 flex items-center gap-2">
                <Edit className="w-5 h-5 text-purple-400" /> Chỉnh sửa lịch uống thuốc
              </h3>
              <button onClick={() => setEditingSched(null)} className="text-slate-400 hover:text-white bg-transparent border-none cursor-pointer">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleUpdateSchedule} className="space-y-3">
              <div>
                <label className="block text-slate-400 text-xs mb-1">Loại thuốc *</label>
                <select
                  value={editSchedForm.medication_id}
                  onChange={(e) => setEditSchedForm({ ...editSchedForm, medication_id: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-purple-500"
                  required
                >
                  {medications.map((med) => (
                    <option key={med.id} value={med.id}>
                      {med.name} ({med.dosage})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-slate-400 text-xs mb-1">Tần suất *</label>
                <input
                  type="text"
                  value={editSchedForm.frequency}
                  onChange={(e) => setEditSchedForm({ ...editSchedForm, frequency: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-purple-500"
                  required
                />
              </div>
              <div>
                <label className="block text-slate-400 text-xs mb-1">Giờ uống quy định (HH:MM) *</label>
                <input
                  type="text"
                  pattern="^([01]\d|2[0-3]):([0-5]\d)$"
                  value={editSchedForm.time_to_take}
                  onChange={(e) => setEditSchedForm({ ...editSchedForm, time_to_take: e.target.value })}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 text-sm focus:outline-none focus:border-purple-500 font-mono"
                  required
                />
              </div>
              <div className="flex justify-end gap-3 pt-3 border-t border-white/8">
                <button type="button" onClick={() => setEditingSched(null)} className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-slate-300 text-sm font-medium border-none cursor-pointer">Hủy</button>
                <button type="submit" disabled={editSchedSubmitting} className="px-5 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-sm font-medium border-none cursor-pointer flex items-center gap-2">
                  {editSchedSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : 'Cập nhật'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ========== MODAL: DELETE CONFIRMATION ========== */}
      {deleteConfirm && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#0f172a] border border-rose-500/30 rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <div className="flex items-center gap-3 text-rose-400">
              <AlertTriangle className="w-7 h-7" />
              <h3 className="font-bold text-white text-lg m-0">Xác nhận xóa dữ liệu</h3>
            </div>
            <p className="text-slate-300 text-sm m-0">
              Bạn có chắc chắn muốn xóa <strong className="text-white">{deleteConfirm.name}</strong>?
              {deleteConfirm.type === 'med' && ' Tất cả lịch uống và dữ liệu liên quan đến loại thuốc này cũng sẽ bị xóa.'}
            </p>
            <div className="flex justify-end gap-3 pt-3 border-t border-white/8">
              <button onClick={() => setDeleteConfirm(null)} className="px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-slate-300 text-sm font-medium border-none cursor-pointer">Hủy bỏ</button>
              <button
                onClick={deleteConfirm.type === 'med' ? handleDeleteMedicationConfirm : handleDeleteScheduleConfirm}
                className="px-5 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-sm font-medium border-none cursor-pointer"
              >
                Xác nhận xóa
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
