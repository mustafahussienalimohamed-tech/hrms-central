import { useEffect, useState } from 'react'
import { RefreshCw } from 'lucide-react'
import api from '../services/api'

interface LeaveReq {
  id: string
  employee_id: string
  leave_type: string
  from_date: string
  to_date: string
  days_count: number
  reason?: string
  status: string
}

const typeLabel: Record<string, string> = {
  annual: 'سنوية',
  casual: 'عارضة',
  sick: 'مرضية',
  unpaid: 'بدون راتب',
  maternity: 'وضع',
  other: 'أخرى',
}

const statusStyle: Record<string, string> = {
  pending: 'bg-yellow-100 text-yellow-700',
  approved: 'bg-green-100 text-green-700',
  rejected: 'bg-red-100 text-red-700',
  cancelled: 'bg-slate-100 text-slate-600',
}

export default function Leaves() {
  const [requests, setRequests] = useState<LeaveReq[]>([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await api.get('/leaves/requests')
      setRequests(data)
    } catch {
      setRequests([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const approve = async (id: string) => {
    await api.post(`/leaves/requests/${id}/approve`)
    load()
  }

  const reject = async (id: string) => {
    await api.post(`/leaves/requests/${id}/reject`)
    load()
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">الإجازات</h1>
          <p className="text-slate-500 mt-1">حسب القانون — 21 يوم سنوي + 6 عارضة — مرضية خصم 25%</p>
        </div>
        <button onClick={load} className="flex items-center gap-2 px-4 py-2 border rounded-lg hover:bg-slate-50">
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          تحديث
        </button>
      </div>

      <div className="bg-white rounded-xl shadow-sm border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 border-b">
            <tr>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">النوع</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">من</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">إلى</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الأيام</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">الحالة</th>
              <th className="text-right px-4 py-3 font-semibold text-slate-600">إجراءات</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {loading ? (
              <tr><td colSpan={6} className="px-4 py-10 text-center text-slate-400">جاري التحميل...</td></tr>
            ) : requests.length === 0 ? (
              <tr><td colSpan={6} className="px-4 py-10 text-center text-slate-400">لا توجد طلبات إجازة</td></tr>
            ) : (
              requests.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">{typeLabel[r.leave_type] || r.leave_type}</td>
                  <td className="px-4 py-3">{r.from_date}</td>
                  <td className="px-4 py-3">{r.to_date}</td>
                  <td className="px-4 py-3">{r.days_count}</td>
                  <td className="px-4 py-3">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${statusStyle[r.status] || ''}`}>
                      {r.status === 'pending' ? 'انتظار' : r.status === 'approved' ? 'معتمد' : r.status === 'rejected' ? 'مرفوض' : r.status}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    {r.status === 'pending' && (
                      <div className="flex gap-2">
                        <button onClick={() => approve(r.id)} className="text-green-600 hover:underline text-xs">اعتماد</button>
                        <button onClick={() => reject(r.id)} className="text-red-600 hover:underline text-xs">رفض</button>
                      </div>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
