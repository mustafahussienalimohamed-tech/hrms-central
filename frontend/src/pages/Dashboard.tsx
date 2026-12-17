import { useEffect, useState } from 'react'
import { Users, Clock, Wallet, TrendingUp, AlertTriangle, UserPlus } from 'lucide-react'
import { getEmployeeCount, getShifts } from '../services/api'

export default function Dashboard() {
  const [stats, setStats] = useState({ total: 0, active: 0 })
  const [shiftsCount, setShiftsCount] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const [count, shifts] = await Promise.all([
          getEmployeeCount().catch(() => ({ total: 0, active: 0 })),
          getShifts().catch(() => []),
        ])
        setStats(count)
        setShiftsCount(shifts.length)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const cards = [
    { label: 'إجمالي الموظفين', value: loading ? '...' : stats.total, icon: Users, color: 'bg-blue-500' },
    { label: 'الموظفين النشطين', value: loading ? '...' : stats.active, icon: UserPlus, color: 'bg-green-500' },
    { label: 'أنواع الورديات', value: loading ? '...' : shiftsCount, icon: Clock, color: 'bg-purple-500' },
    { label: 'إجمالي المرتبات (قريباً)', value: '—', icon: Wallet, color: 'bg-emerald-500' },
    { label: 'معدل دوران العمالة', value: '—', icon: TrendingUp, color: 'bg-amber-500' },
    { label: 'عقود قريبة من الانتهاء', value: '—', icon: AlertTriangle, color: 'bg-rose-500' },
  ]

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">لوحة التحكم</h1>
        <p className="text-slate-500 mt-1">نظرة عامة على مؤشرات الموارد البشرية والأجور</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {cards.map((stat) => (
          <div
            key={stat.label}
            className="bg-white rounded-xl shadow-sm border border-slate-100 p-6 hover:shadow-md transition-shadow"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm text-slate-500">{stat.label}</p>
                <p className="text-3xl font-bold text-slate-800 mt-2">{stat.value}</p>
              </div>
              <div className={`${stat.color} p-3 rounded-lg text-white`}>
                <stat.icon className="w-6 h-6" />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-sm border border-slate-100 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">مراحل اعتماد المسير</h3>
          <div className="space-y-3">
            {[
              { step: 1, title: 'إعداد المسير', role: 'رئيس قسم المرتبات' },
              { step: 2, title: 'اعتماد الموارد البشرية', role: 'مدير HR' },
              { step: 3, title: 'المراجعة الداخلية', role: 'المراجع الداخلي' },
              { step: 4, title: 'الاعتماد المالي', role: 'المدير المالي' },
              { step: 5, title: 'الاعتماد النهائي', role: 'المدير التنفيذي' },
            ].map((s) => (
              <div key={s.step} className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center text-sm font-bold">
                  {s.step}
                </div>
                <div>
                  <p className="text-sm font-medium text-slate-800">{s.title}</p>
                  <p className="text-xs text-slate-500">{s.role}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-100 p-6">
          <h3 className="font-semibold text-slate-800 mb-4">ملاحظات هامة حسب المواصفات</h3>
          <ul className="text-sm text-slate-600 space-y-2 list-disc list-inside">
            <li>أي زيادة مالية على الراتب تحتاج اعتماد رئيس المرتبات ثم مدير الموارد البشرية</li>
            <li>رقابة كاملة على أي تعديل في البصمة أو بيانات تؤثر على الراتب</li>
            <li>المسير النهائي يصدر PDF رسمي موقع بعد اعتماد المدير التنفيذي</li>
            <li>الإجازة المرضية: خصم 25% من قيمة اليوم</li>
            <li>منع إنهاء الخدمة مع وجود سلفة قائمة</li>
            <li>الورديات المتغيرة + شاشة استثناءات يومية/فترية</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
