import { Outlet, NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Users,
  Clock,
  Wallet,
  CalendarDays,
  Banknote,
  FileText,
  Settings,
  LogOut,
  Building2,
} from 'lucide-react'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'لوحة التحكم' },
  { to: '/employees', icon: Users, label: 'الموظفين' },
  { to: '/attendance', icon: Clock, label: 'الحضور والورديات' },
  { to: '/leaves', icon: CalendarDays, label: 'الإجازات' },
  { to: '/payroll', icon: Wallet, label: 'الرواتب والمسيرات' },
  { to: '/advances', icon: Banknote, label: 'السلف' },
  { to: '/reports', icon: FileText, label: 'التقارير' },
  { to: '/settings', icon: Settings, label: 'الإعدادات' },
]

export default function Layout() {
  return (
    <div className="flex h-screen bg-slate-50">
      <aside className="w-64 bg-primary-900 text-white flex flex-col shrink-0">
        <div className="p-5 border-b border-primary-800">
          <div className="flex items-center gap-3">
            <Building2 className="w-8 h-8" />
            <div>
              <h1 className="font-bold text-lg leading-tight">نظام الموارد البشرية</h1>
              <p className="text-xs text-primary-300">HRMS Central</p>
            </div>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-0.5 overflow-y-auto">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-2.5 rounded-lg transition-colors text-sm ${
                  isActive
                    ? 'bg-primary-700 text-white'
                    : 'text-primary-200 hover:bg-primary-800 hover:text-white'
                }`
              }
            >
              <item.icon className="w-5 h-5 shrink-0" />
              <span className="font-medium">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-3 border-t border-primary-800">
          <button
            onClick={() => {
              localStorage.removeItem('token')
              window.location.href = '/login'
            }}
            className="flex items-center gap-3 px-4 py-2.5 w-full text-primary-200 hover:bg-primary-800 hover:text-white rounded-lg transition-colors text-sm"
          >
            <LogOut className="w-5 h-5" />
            <span>تسجيل الخروج</span>
          </button>
        </div>
      </aside>

      <main className="flex-1 overflow-auto">
        <header className="bg-white border-b border-slate-200 px-8 py-3.5 sticky top-0 z-10">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-800">
              نظام الموارد البشرية والأجور المركزي
            </h2>
            <div className="flex items-center gap-3">
              <span className="text-xs text-slate-400">ديسمبر 2026</span>
              <div className="w-8 h-8 rounded-full bg-primary-600 text-white flex items-center justify-center text-sm font-bold">
                م
              </div>
            </div>
          </div>
        </header>
        <div className="p-6 md:p-8">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
