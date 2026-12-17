import { useEffect, useState } from 'react'
import { Plus, RefreshCw, ChevronLeft } from 'lucide-react'
import api from '../services/api'

interface PayrollRun {
  id: string
  period_type: string
  period_start: string
  period_end: string
  status: string
  status_label: string
  total_gross: number
  total_net: number
  employees_count: number
}

const periodLabel: Record<string, string> = {
  weekly: 'أسبوعي',
  monthly: 'شهري',
  production: 'إنتاج',
}

export default function Payroll() {
  const [runs, setRuns] = useState<PayrollRun[]>([])
  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(false)
  const [selected, setSelected] = useState<string | null>(null)
  const [items, setItems] = useState<any[]>([])

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await api.get('/payroll/runs')
      setRuns(data)
    } catch {
      setRuns([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const createRun = async () => {
    setCreating(true)
    try {
      const today = new Date()
      const start = new Date(today.getFullYear(), today.getMonth(), 1)
      const end = new Date(today.getFullYear(), today.getMonth() + 1, 0)
      await api.post('/payroll/runs', {
        period_type: 'monthly',
        period_start: start.toISOString().slice(0, 10),
        period_end: end.toISOString().slice(0, 10),
        payment_date: end.toISOString().slice(0, 10),
      })
      load()
    } finally {
      setCreating(false)
    }
  }

  const generate = async (id: string) => {
    await api.post(`/payroll/runs/${id}/generate`)
    load()
  }

  const approve = async (id: string) => {
    await api.post(`/payroll/runs/${id}/approve`)
    load()
  }

  const viewItems = async (id: string) => {
    setSelected(id)
    const { data } = await api.get(`/payroll/runs/${id}/items`)
    setItems(data)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">الرواتب والمسيرات</h1>
          <p className="text-slate-500 mt-1">أسبوعي / شهري / إنتاج — اعتماد خماسي حسب المواصفات</p>
        </div>
        <div className="flex gap-2">
          <button onClick={load} className="flex items-center gap-2 px-4 py-2 border rounded-lg hover:bg-slate-50">
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
          <button
            onClick={createRun}
            disabled={creating}
            className="flex items-center gap-2 bg-primary-600 text-white px-5 py-2.5 rounded-lg hover:bg-primary-700 disabled:opacity-50"
          >
            <Plus className="w-5 h-5" />
            مسير جديد
          </button>
        </div>
      </div>

      {/* Approval flow visual */}
      <div className="bg-white rounded-xl border p-5">
        <h3 className="font-semibold text-slate-800 mb-3 text-sm">مسار الاعتماد</h3>
        <div className="flex items-center gap-1 text-xs flex-wrap">
          {['مسودة', 'إعداد', 'HR', 'مراجعة', 'مالية', 'تنفيذي', 'نهائي'].map((s, i) => (
            <span key={s} className="flex items-center gap-1">
              <span className="bg-slate-100 px-2 py-1 rounded">{s}</span>
              {i < 6 && <ChevronLeft className="w-3 h-3 text-slate-400" />}
            </span>
          ))}
        </div>
      </div>

      {/* Runs list */}
      <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 border-b">
            <tr>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">النوع</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الفترة</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الموظفين</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الإجمالي</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الصافي</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الحالة</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">إجراءات</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {loading ? (
              <tr><td colSpan={7} className="px-4 py-10 text-center text-slate-400">جاري التحميل...</td></tr>
            ) : runs.length === 0 ? (
              <tr><td colSpan={7} className="px-4 py-10 text-center text-slate-400">لا توجد مسيرات — أنشئ مسير جديد</td></tr>
            ) : (
              runs.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">{periodLabel[r.period_type] || r.period_type}</td>
                  <td className="px-4 py-3 font-mono text-xs">{r.period_start} ← {r.period_end}</td>
                  <td className="px-4 py-3">{r.employees_count}</td>
                  <td className="px-4 py-3">{Number(r.total_gross).toLocaleString('ar-EG')}</td>
                  <td className="px-4 py-3 font-medium">{Number(r.total_net).toLocaleString('ar-EG')}</td>
                  <td className="px-4 py-3">
                    <span className="bg-blue-50 text-blue-700 px-2 py-0.5 rounded-full text-xs">
                      {r.status_label || r.status}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2 text-xs">
                      {r.status === 'draft' && (
                        <button onClick={() => generate(r.id)} className="text-primary-600 hover:underline">توليد</button>
                      )}
                      {!['finalized', 'draft'].includes(r.status) && (
                        <button onClick={() => approve(r.id)} className="text-green-600 hover:underline">اعتماد التالي</button>
                      )}
                      <button onClick={() => viewItems(r.id)} className="text-slate-600 hover:underline">البنود</button>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Items modal */}
      {selected && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-3xl max-h-[80vh] overflow-auto p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-bold">بنود المسير</h2>
              <button onClick={() => setSelected(null)} className="text-slate-500 hover:text-slate-800">إغلاق</button>
            </div>
            <table className="w-full text-sm">
              <thead className="bg-slate-50">
                <tr>
                  <th className="text-right px-3 py-2">أساسي</th>
                  <th className="text-right px-3 py-2">بدلات</th>
                  <th className="text-right px-3 py-2">إجمالي</th>
                  <th className="text-right px-3 py-2">تأمين</th>
                  <th className="text-right px-3 py-2">صافي</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {items.map((it) => (
                  <tr key={it.id}>
                    <td className="px-3 py-2">{Number(it.basic_salary).toLocaleString('ar-EG')}</td>
                    <td className="px-3 py-2">{Number(it.allowances).toLocaleString('ar-EG')}</td>
                    <td className="px-3 py-2">{Number(it.gross_salary).toLocaleString('ar-EG')}</td>
                    <td className="px-3 py-2">{Number(it.insurance_employee).toLocaleString('ar-EG')}</td>
                    <td className="px-3 py-2 font-medium">{Number(it.net_salary).toLocaleString('ar-EG')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
