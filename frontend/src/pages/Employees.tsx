import { useEffect, useState } from 'react'
import { Plus, Search, RefreshCw } from 'lucide-react'
import { getEmployees, createEmployee, Employee } from '../services/api'

const statusLabel: Record<string, string> = {
  active: 'نشط',
  probation: 'تحت التجربة',
  suspended: 'موقوف',
  terminated: 'منتهي الخدمة',
  resigned: 'استقالة',
  contract_ended: 'انتهى العقد',
}

const statusColor: Record<string, string> = {
  active: 'bg-green-100 text-green-700',
  probation: 'bg-yellow-100 text-yellow-700',
  suspended: 'bg-orange-100 text-orange-700',
  terminated: 'bg-red-100 text-red-700',
  resigned: 'bg-slate-100 text-slate-600',
  contract_ended: 'bg-slate-100 text-slate-600',
}

export default function Employees() {
  const [employees, setEmployees] = useState<Employee[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({
    emp_code: '',
    full_name_ar: '',
    job_title: '',
    basic_salary: '',
    hire_date: new Date().toISOString().slice(0, 10),
    phone_primary: '',
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await getEmployees({ search: search || undefined, limit: 100 })
      setEmployees(data)
    } catch (e: any) {
      setError('تعذر تحميل البيانات. تأكد من تشغيل الـ Backend.')
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    load()
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      await createEmployee({
        emp_code: form.emp_code,
        full_name_ar: form.full_name_ar,
        job_title: form.job_title || undefined,
        basic_salary: Number(form.basic_salary) || 0,
        hire_date: form.hire_date,
        phone_primary: form.phone_primary || undefined,
        status: 'active',
      } as any)
      setShowForm(false)
      setForm({
        emp_code: '',
        full_name_ar: '',
        job_title: '',
        basic_salary: '',
        hire_date: new Date().toISOString().slice(0, 10),
        phone_primary: '',
      })
      load()
    } catch (e: any) {
      setError(e.response?.data?.detail || 'حدث خطأ أثناء الحفظ')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">إدارة الموظفين</h1>
          <p className="text-slate-500 mt-1">ملف الموظف الشامل — {employees.length} موظف</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={load}
            className="flex items-center gap-2 px-4 py-2.5 border border-slate-200 rounded-lg hover:bg-slate-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            تحديث
          </button>
          <button
            onClick={() => setShowForm(true)}
            className="flex items-center gap-2 bg-primary-600 text-white px-5 py-2.5 rounded-lg hover:bg-primary-700 transition-colors font-medium"
          >
            <Plus className="w-5 h-5" />
            إضافة موظف
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          {error}
        </div>
      )}

      {/* Search */}
      <form onSubmit={handleSearch} className="bg-white rounded-xl shadow-sm border border-slate-100 p-4">
        <div className="flex gap-4">
          <div className="flex-1 relative">
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="بحث بكود الموظف، الاسم، الرقم القومي، المسمى..."
              className="w-full pr-10 pl-4 py-2.5 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          <button
            type="submit"
            className="flex items-center gap-2 px-5 py-2.5 bg-slate-800 text-white rounded-lg hover:bg-slate-700"
          >
            بحث
          </button>
        </div>
      </form>

      {/* Table */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-100 overflow-hidden">
        <table className="w-full">
          <thead className="bg-slate-50 border-b border-slate-100">
            <tr>
              <th className="text-right px-6 py-3 text-sm font-semibold text-slate-600">الكود</th>
              <th className="text-right px-6 py-3 text-sm font-semibold text-slate-600">الاسم</th>
              <th className="text-right px-6 py-3 text-sm font-semibold text-slate-600">المسمى الوظيفي</th>
              <th className="text-right px-6 py-3 text-sm font-semibold text-slate-600">الراتب الأساسي</th>
              <th className="text-right px-6 py-3 text-sm font-semibold text-slate-600">تاريخ التعيين</th>
              <th className="text-right px-6 py-3 text-sm font-semibold text-slate-600">الحالة</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading ? (
              <tr>
                <td colSpan={6} className="px-6 py-12 text-center text-slate-400">
                  جاري التحميل...
                </td>
              </tr>
            ) : employees.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-6 py-12 text-center text-slate-400">
                  لا توجد بيانات — اضغط "إضافة موظف" أو شغّل سكربت التهيئة (seed)
                </td>
              </tr>
            ) : (
              employees.map((emp) => (
                <tr key={emp.id} className="hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-3.5 text-sm font-mono text-slate-700">{emp.emp_code}</td>
                  <td className="px-6 py-3.5 text-sm font-medium text-slate-800">{emp.full_name_ar}</td>
                  <td className="px-6 py-3.5 text-sm text-slate-600">{emp.job_title || '—'}</td>
                  <td className="px-6 py-3.5 text-sm text-slate-700">
                    {Number(emp.basic_salary).toLocaleString('ar-EG')} ج.م
                  </td>
                  <td className="px-6 py-3.5 text-sm text-slate-600">{emp.hire_date}</td>
                  <td className="px-6 py-3.5">
                    <span className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColor[emp.status] || 'bg-slate-100'}`}>
                      {statusLabel[emp.status] || emp.status}
                    </span>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Add Employee Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg p-6">
            <h2 className="text-xl font-bold text-slate-800 mb-5">إضافة موظف جديد</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">كود الموظف *</label>
                  <input
                    required
                    value={form.emp_code}
                    onChange={(e) => setForm({ ...form, emp_code: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 outline-none"
                    placeholder="EMP006"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">تاريخ التعيين *</label>
                  <input
                    required
                    type="date"
                    value={form.hire_date}
                    onChange={(e) => setForm({ ...form, hire_date: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 outline-none"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">الاسم بالكامل *</label>
                <input
                  required
                  value={form.full_name_ar}
                  onChange={(e) => setForm({ ...form, full_name_ar: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 outline-none"
                  placeholder="الاسم رباعي"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">المسمى الوظيفي</label>
                  <input
                    value={form.job_title}
                    onChange={(e) => setForm({ ...form, job_title: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">الراتب الأساسي</label>
                  <input
                    type="number"
                    value={form.basic_salary}
                    onChange={(e) => setForm({ ...form, basic_salary: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 outline-none"
                    placeholder="0"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">رقم الهاتف</label>
                <input
                  value={form.phone_primary}
                  onChange={(e) => setForm({ ...form, phone_primary: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500 outline-none"
                />
              </div>
              <div className="flex gap-3 pt-2">
                <button
                  type="submit"
                  disabled={saving}
                  className="flex-1 bg-primary-600 text-white py-2.5 rounded-lg font-medium hover:bg-primary-700 disabled:opacity-50"
                >
                  {saving ? 'جاري الحفظ...' : 'حفظ'}
                </button>
                <button
                  type="button"
                  onClick={() => setShowForm(false)}
                  className="flex-1 border border-slate-200 py-2.5 rounded-lg hover:bg-slate-50"
                >
                  إلغاء
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
