import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import toast, { Toaster } from 'react-hot-toast';
import { LogOut, Pill, CalendarClock, ClipboardList, BarChart3, LayoutDashboard, Plus, Loader2 } from 'lucide-react';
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

  // Form state - Medication
  const [medForm, setMedForm] = useState({ name: '', form: '', dosage: '', stock: '' });
  const [medSubmitting, setMedSubmitting] = useState(false);

  // Form state - Schedule
  const [schedForm, setSchedForm] = useState({ medication_id: '', frequency: '', time_to_take: '' });
  const [schedSubmitting, setSchedSubmitting] = useState(false);

  // Form state - Log
  const [logForm, setLogForm] = useState({ schedule_id: '', status: 'Taken' });
  const [logSubmitting, setLogSubmitting] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // Load all data on mount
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
        statsService.getCompliance(),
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
      toast.error('Không thể tải dữ liệu.');
      setError(true);
    } finally {
      setLoading(false);
    }
  };

  // Helper functions for data mapping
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
    setMedSubmitting(true);
    try {
      await medicationService.create({
        name: medForm.name.trim(),
        form: medForm.form.trim(),
        dosage: medForm.dosage.trim(),
        stock: Number(medForm.stock),
      });
      toast.success('Thuốc đã được lưu thành công!');
      setMedForm({ name: '', form: '', dosage: '', stock: '' });
      // Refresh medications list
      const updated = await medicationService.getAll();
      setMedications(updated);
    } catch (error) {
      const msg = error.response?.data?.detail || 'Lưu thuốc thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setMedSubmitting(false);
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
    } catch (error) {
      const msg = error.response?.data?.detail || 'Tạo lịch thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setSchedSubmitting(false);
    }
  };

  // ===== CRUD: Log =====
  const handleCreateLog = async (e) => {
    e.preventDefault();
    setLogSubmitting(true);
    try {
      await logService.create({
        schedule_id: Number(logForm.schedule_id),
        status: logForm.status,
      });
      toast.success('Nhật ký đã được ghi nhận!');
      setLogForm({ schedule_id: '', status: 'Taken' });
      const [updatedLogs, updatedStats] = await Promise.all([
        logService.getAll(),
        statsService.getCompliance(),
      ]);
      setLogs(updatedLogs);
      setStats(updatedStats);
    } catch (error) {
      const msg = error.response?.data?.detail || 'Ghi nhật ký thất bại.';
      toast.error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setLogSubmitting(false);
    }
  };

  // ===== Delete Medication =====
  const handleDeleteMedication = async (id) => {
    try {
      await medicationService.delete(id);
      toast.success('Đã xóa thuốc.');
      setMedications((prev) => prev.filter((m) => m.id !== id));
    } catch (error) {
      toast.error('Xóa thuốc thất bại.');
    }
  };

  // Nav items
  const navItems = [
    { id: 'overview', label: 'Tổng quan', icon: LayoutDashboard },
    { id: 'medications', label: 'Thuốc', icon: Pill },
    { id: 'schedules', label: 'Lịch uống', icon: CalendarClock },
    { id: 'logs', label: 'Nhật ký', icon: ClipboardList },
    { id: 'stats', label: 'Thống kê', icon: BarChart3 },
  ];

  const viewTitles = {
    overview: 'Tổng quan',
    medications: 'Thuốc',
    schedules: 'Lịch uống',
    logs: 'Nhật ký',
    stats: 'Thống kê',
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#07111f] flex items-center justify-center">
        <Loader2 className="animate-spin h-10 w-10 text-indigo-500" />
      </div>
    );
  }

  if (error && medications.length === 0 && schedules.length === 0) {
    return (
      <div className="min-h-screen bg-[#07111f] flex flex-col items-center justify-center text-slate-200">
        <div className="text-red-400 mb-4">
          <svg xmlns="http://www.w3.org/2000/svg" className="h-16 w-16" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </div>
        <h2 className="text-2xl font-bold mb-2">Lỗi kết nối máy chủ</h2>
        <p className="text-slate-400 mb-6 text-center max-w-md">
          Không thể lấy dữ liệu từ máy chủ. Vui lòng kiểm tra kết nối mạng hoặc thử lại sau.
        </p>
        <button
          onClick={loadAllData}
          className="px-6 py-3 rounded-full bg-indigo-600 hover:bg-indigo-500 transition-colors"
        >
          Thử lại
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
          <div className="text-2xl p-2.5 rounded-xl bg-gradient-to-br from-indigo-600 to-purple-700">💊</div>
          <div>
            <h1 className="text-lg font-bold m-0">Medisafe</h1>
            <p className="text-slate-400 text-xs m-0">Medication Care</p>
          </div>
        </div>
        <nav className="flex flex-col gap-2.5 flex-1">
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setActiveView(item.id)}
              className={`flex items-center gap-3 text-left px-3.5 py-3 rounded-xl border-none cursor-pointer transition-all duration-200 ${
                activeView === item.id
                  ? 'bg-indigo-600/20 text-white'
                  : 'bg-transparent text-slate-300 hover:bg-indigo-600/10'
              }`}
            >
              <item.icon className="h-5 w-5" />
              {item.label}
            </button>
          ))}
        </nav>
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 text-left px-3.5 py-3 rounded-xl border-none cursor-pointer bg-transparent text-red-400 hover:bg-red-500/10 transition-all duration-200 mt-4"
        >
          <LogOut className="h-5 w-5" />
          Đăng xuất
        </button>
      </aside>

      {/* Mobile nav */}
      <div className="hidden max-md:flex fixed bottom-0 left-0 right-0 bg-[rgba(8,15,28,0.98)] border-t border-white/8 z-50">
        {navItems.map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveView(item.id)}
            className={`flex-1 flex flex-col items-center py-2.5 border-none cursor-pointer text-xs ${
              activeView === item.id ? 'text-indigo-400' : 'text-slate-400'
            } bg-transparent`}
          >
            <item.icon className="h-5 w-5 mb-1" />
            {item.label}
          </button>
        ))}
      </div>

      {/* Main Panel */}
      <main className="flex-1 p-6 overflow-auto max-md:pb-20">
        {/* Topbar */}
        <header className="flex justify-between items-center mb-5">
          <div>
            <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs m-0 mb-1">Dashboard</p>
            <h2 className="text-2xl font-bold m-0">{viewTitles[activeView]}</h2>
          </div>
          <div className="flex items-center gap-3">
            <div className="px-3 py-2 rounded-full bg-emerald-400/14 text-emerald-400 text-sm">● Backend online</div>
            <button
              onClick={handleLogout}
              className="md:hidden flex items-center gap-2 px-3 py-2 rounded-full bg-red-500/14 text-red-400 text-sm border-none cursor-pointer"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </header>

        {/* ========== OVERVIEW ========== */}
        {activeView === 'overview' && (
          <div>
            {/* Hero Card */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg flex justify-between items-center gap-5 mb-5 max-md:flex-col max-md:items-start">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs m-0 mb-1">Hệ thống quản lý thuốc</p>
                <h3 className="text-xl font-bold my-1.5">Quản lý lịch uống thuốc một cách hiện đại và dễ dàng.</h3>
                <p className="text-slate-400 m-0">Giao diện được thiết kế để hỗ trợ theo dõi thuốc, lịch uống và tỉ lệ tuân thủ.</p>
              </div>
              <button
                onClick={() => setActiveView('medications')}
                className="border-none px-4 py-3 rounded-full bg-gradient-to-br from-indigo-600 to-purple-800 text-white cursor-pointer whitespace-nowrap flex items-center gap-2 hover:from-indigo-500 hover:to-purple-700 transition-all"
              >
                <Plus className="h-4 w-4" /> Thêm thuốc mới
              </button>
            </div>

            {/* Stats Grid */}
            <div className="grid gap-4 grid-cols-3 max-md:grid-cols-1">
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <p className="text-slate-400 m-0 text-sm">Tổng thuốc</p>
                <h3 className="text-3xl font-bold mt-1.5 m-0">{medications.length}</h3>
              </div>
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <p className="text-slate-400 m-0 text-sm">Tỷ lệ tuân thủ</p>
                <h3 className="text-3xl font-bold mt-1.5 m-0">{stats.taken_percentage}%</h3>
              </div>
              <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
                <p className="text-slate-400 m-0 text-sm">Lịch hôm nay</p>
                <h3 className="text-3xl font-bold mt-1.5 m-0">{schedules.length}</h3>
              </div>
            </div>
          </div>
        )}

        {/* ========== MEDICATIONS ========== */}
        {activeView === 'medications' && (
          <div>
            <div className="flex justify-between items-center mb-4">
              <div>
                <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs m-0 mb-1">Quản lý thuốc</p>
                <h3 className="text-lg font-bold m-0">Danh sách thuốc</h3>
              </div>
            </div>

            {/* Form thêm thuốc */}
            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg mb-4">
              <form onSubmit={handleCreateMedication} className="grid gap-3 grid-cols-4 max-md:grid-cols-1">
                <input
                  type="text"
                  placeholder="Tên thuốc"
                  value={medForm.name}
                  onChange={(e) => setMedForm({ ...medForm, name: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 placeholder-slate-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Dạng bào chế"
                  value={medForm.form}
                  onChange={(e) => setMedForm({ ...medForm, form: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 placeholder-slate-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Liều lượng"
                  value={medForm.dosage}
                  onChange={(e) => setMedForm({ ...medForm, dosage: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 placeholder-slate-500"
                  required
                />
                <div className="flex gap-3">
                  <input
                    type="number"
                    placeholder="Tồn kho"
                    min="0"
                    step="0.1"
                    value={medForm.stock}
                    onChange={(e) => setMedForm({ ...medForm, stock: e.target.value })}
                    className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 placeholder-slate-500"
                    required
                  />
                  <button
                    type="submit"
                    disabled={medSubmitting}
                    className="border-none px-5 py-3 rounded-full bg-gradient-to-br from-indigo-600 to-purple-800 text-white cursor-pointer whitespace-nowrap disabled:opacity-50 flex items-center gap-2"
                  >
                    {medSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : 'Lưu'}
                  </button>
                </div>
              </form>
            </div>

            {/* Danh sách thuốc */}
            <div className="grid gap-3">
              {medications.length === 0 ? (
                <div className="p-4 rounded-2xl bg-white/3 border border-white/8 text-slate-400">
                  Chưa có thuốc nào. Hãy thêm thuốc đầu tiên.
                </div>
              ) : (
                medications.map((med) => (
                  <div key={med.id} className="p-4 rounded-2xl bg-white/3 border border-white/8 flex justify-between items-center">
                    <div>
                      <h4 className="font-semibold m-0 mb-2">{med.name}</h4>
                      <p className="text-slate-400 text-sm m-0">Dạng: {med.form} • Liều: {med.dosage}</p>
                      <p className="text-slate-400 text-sm m-0">Tồn kho: {med.stock}</p>
                    </div>
                    <button
                      onClick={() => handleDeleteMedication(med.id)}
                      className="border-none px-3 py-2 rounded-lg bg-red-500/14 text-red-400 cursor-pointer hover:bg-red-500/25 transition-all text-sm"
                    >
                      Xóa
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {/* ========== SCHEDULES ========== */}
        {activeView === 'schedules' && (
          <div>
            <div className="mb-4">
              <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs m-0 mb-1">Quản lý lịch uống</p>
              <h3 className="text-lg font-bold m-0">Thiết lập lịch</h3>
            </div>

            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg mb-4">
              <form onSubmit={handleCreateSchedule} className="grid gap-3 grid-cols-4 max-md:grid-cols-1">
                <select
                  value={schedForm.medication_id}
                  onChange={(e) => setSchedForm({ ...schedForm, medication_id: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200"
                  required
                >
                  <option value="">-- Chọn thuốc --</option>
                  {medications.map((med) => (
                    <option key={med.id} value={med.id}>
                      {med.name} - {med.dosage} ({med.form}) [Còn: {med.stock}]
                    </option>
                  ))}
                </select>
                <input
                  type="text"
                  placeholder="Tần suất"
                  value={schedForm.frequency}
                  onChange={(e) => setSchedForm({ ...schedForm, frequency: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 placeholder-slate-500"
                  required
                />
                <input
                  type="text"
                  placeholder="Giờ uống (HH:MM)"
                  value={schedForm.time_to_take}
                  onChange={(e) => setSchedForm({ ...schedForm, time_to_take: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200 placeholder-slate-500"
                  required
                />
                <button
                  type="submit"
                  disabled={schedSubmitting}
                  className="border-none px-5 py-3 rounded-full bg-gradient-to-br from-indigo-600 to-purple-800 text-white cursor-pointer disabled:opacity-50 flex items-center gap-2 justify-center"
                >
                  {schedSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : 'Lưu lịch'}
                </button>
              </form>
            </div>

            <div className="grid gap-3">
              {schedules.length === 0 ? (
                <div className="p-4 rounded-2xl bg-white/3 border border-white/8 text-slate-400">
                  Chưa có lịch uống nào.
                </div>
              ) : (
                schedules.map((item) => (
                  <div key={item.id} className="p-4 rounded-2xl bg-white/3 border border-white/8">
                    <h4 className="font-semibold m-0 mb-2">Lịch #{item.id}</h4>
                    <p className="text-slate-400 text-sm m-0">Thuốc: <strong className="text-slate-200">{getMedicationName(item.medication_id)}</strong> • Tần suất: {item.frequency}</p>
                    <p className="text-slate-400 text-sm m-0">Giờ uống: {item.time_to_take}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {/* ========== LOGS ========== */}
        {activeView === 'logs' && (
          <div>
            <div className="mb-4">
              <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs m-0 mb-1">Nhật ký</p>
              <h3 className="text-lg font-bold m-0">Ghi nhận hành động</h3>
            </div>

            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg mb-4">
              <form onSubmit={handleCreateLog} className="grid gap-3 grid-cols-3 max-md:grid-cols-1">
                <select
                  value={logForm.schedule_id}
                  onChange={(e) => setLogForm({ ...logForm, schedule_id: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200"
                  required
                >
                  <option value="">-- Chọn lịch uống --</option>
                  {schedules.map((sched) => (
                    <option key={sched.id} value={sched.id}>
                      {getMedicationName(sched.medication_id)} - {sched.frequency} ({sched.time_to_take})
                    </option>
                  ))}
                </select>
                <select
                  value={logForm.status}
                  onChange={(e) => setLogForm({ ...logForm, status: e.target.value })}
                  className="w-full px-3.5 py-3 rounded-xl border border-white/8 bg-[#111c31] text-slate-200"
                >
                  <option value="Taken">Đã uống</option>
                  <option value="Skipped">Bỏ lỡ</option>
                  <option value="Snoozed">Tạm hoãn</option>
                </select>
                <button
                  type="submit"
                  disabled={logSubmitting}
                  className="border-none px-5 py-3 rounded-full bg-gradient-to-br from-indigo-600 to-purple-800 text-white cursor-pointer disabled:opacity-50 flex items-center gap-2 justify-center"
                >
                  {logSubmitting ? <Loader2 className="animate-spin h-4 w-4" /> : 'Ghi nhận'}
                </button>
              </form>
            </div>

            <div className="grid gap-3">
              {logs.length === 0 ? (
                <div className="p-4 rounded-2xl bg-white/3 border border-white/8 text-slate-400">
                  Chưa có nhật ký nào.
                </div>
              ) : (
                logs.map((item) => (
                  <div key={item.id} className="p-4 rounded-2xl bg-white/3 border border-white/8">
                    <h4 className="font-semibold m-0 mb-2">{item.status}</h4>
                    <p className="text-slate-400 text-sm m-0">Chi tiết: <strong className="text-slate-200">{getScheduleDetails(item.schedule_id)}</strong></p>
                    <p className="text-slate-400 text-sm m-0">Thời gian: {new Date(item.timestamp).toLocaleString('vi-VN')}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {/* ========== STATS ========== */}
        {activeView === 'stats' && (
          <div>
            <div className="mb-4">
              <p className="uppercase text-emerald-400 tracking-[0.24em] text-xs m-0 mb-1">Thống kê</p>
              <h3 className="text-lg font-bold m-0">Tuân thủ trong 7 ngày</h3>
            </div>

            <div className="bg-[#0f172a] border border-white/8 rounded-2xl p-5 shadow-lg">
              <div className="flex justify-between py-1.5">
                <span>Đã uống</span>
                <strong>{stats.taken_percentage}%</strong>
              </div>
              <div className="h-2.5 bg-white/8 rounded-full overflow-hidden mb-3">
                <div
                  className="h-full bg-emerald-400 rounded-full transition-all duration-300"
                  style={{ width: `${stats.taken_percentage}%` }}
                />
              </div>
              <div className="flex justify-between py-1.5">
                <span>Bỏ qua</span>
                <strong>{stats.skipped_percentage}%</strong>
              </div>
              <div className="h-2.5 bg-white/8 rounded-full overflow-hidden mb-3">
                <div
                  className="h-full bg-rose-400 rounded-full transition-all duration-300"
                  style={{ width: `${stats.skipped_percentage}%` }}
                />
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default Dashboard;
