import { useEffect, useState } from 'react'
import { getShifts } from '../services/api'
import { Clock, Plus } from 'lucide-react'

const typeLabel: Record<string, string> = {
  morning: 'صباحية',
  evening: 'مسائية',
  night: 'ليلية',
  variable: 'متغيرة',
}

export default function Attendance() {
  const [shifts, setShifts] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getShifts()
      .then(setShifts)
      .catch(() => setShifts([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">الحضور والورديات</h1>
          <p className="text-slate-500 mt-1">إدارة الحضور، الورديات المتغيرة، وشاشة الاستثناءات</p>
        </div>
      </div>

      {/* Shifts */}
      <div>
        <h2 className="text-lg font-semibold text-slate-800 mb-3">أنواع الورديات</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {loading ? (
            <p className="text-slate-400 col-span-4">جاري التحميل...</p>
          ) : shifts.length === 0 ? (
            <p className="text-slate-400 col-span-4">لا توجد ورديات — شغّل seed.py</p>
          ) : (
            shifts.map((s) => (
              <div key={s.id} className="bg-white rounded-xl border border-slate-100 p-5">
                <div className="flex items-center gap-2 mb-2">
                  <Clock className="w-5 h-5 text-primary-600" />
                  <span className="font-semibold text-slate-800">{s.name_ar}</span>
                </div>
                <p className="text-sm text-slate-500">
                  {typeLabel[s.shift_type] || s.shift_type}
                  {s.is_flexible && ' (مرنة)'}
                </p>
                <p className="text-sm text-slate-600 mt-1 font-mono">
                  {String(s.start_time).slice(0, 5)} — {String(s.end_time).slice(0, 5)}
                </p>
                <p className="text-xs text-slate-400 mt-1">{s.work_hours} ساعات</p>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Exceptions screen placeholder */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-100 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-slate-800">شاشة الاستثناءات والحركات اليومية/الفترية</h3>
          <button className="flex items-center gap-2 text-sm bg-primary-50 text-primary-700 px-3 py-1.5 rounded-lg hover:bg-primary-100">
            <Plus className="w-4 h-4" />
            إضافة حركة
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50">
              <tr>
                <th className="text-right px-4 py-2 text-slate-600">نوع الحركة</th>
                <th className="text-right px-4 py-2 text-slate-600">التأثير</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {[
                ['تغيير الوردية ليوم', 'حساب الحضور حسب الوردية الجديدة'],
                ['تغيير ساعات العمل ليوم/فترة', 'إعادة حساب الساعات والإضافي'],
                ['إذن', 'يؤثر على التأخير/الخصم حسب القواعد'],
                ['مأمورية', 'لا يحسب غياب ولا تأخير'],
                ['إجازة', 'خصم من الرصيد + تأثير على الأجر'],
                ['جزاء', 'يظهر في المسير'],
                ['مكافأة', 'يظهر في المسير (يحتاج اعتماد)'],
              ].map(([type, effect]) => (
                <tr key={type}>
                  <td className="px-4 py-2.5 font-medium text-slate-700">{type}</td>
                  <td className="px-4 py-2.5 text-slate-500">{effect}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
