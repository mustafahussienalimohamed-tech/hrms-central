import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// إضافة التوكن تلقائياً إن وُجد
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// ========== Auth ==========
export const login = async (username: string, password: string) => {
  const form = new URLSearchParams()
  form.append('username', username)
  form.append('password', password)
  const { data } = await api.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
  localStorage.setItem('token', data.access_token)
  return data
}

export const logout = () => {
  localStorage.removeItem('token')
}

// ========== Employees ==========
export interface Employee {
  id: string
  emp_code: string
  full_name_ar: string
  full_name_en?: string
  national_id?: string
  job_title?: string
  status: string
  hire_date: string
  basic_salary: number
  total_salary?: number
  site_id?: string
  department_id?: string
  phone_primary?: string
  gender?: string
}

export const getEmployees = async (params?: {
  search?: string
  status?: string
  skip?: number
  limit?: number
}) => {
  const { data } = await api.get<Employee[]>('/employees/', { params })
  return data
}

export const getEmployeeCount = async () => {
  const { data } = await api.get<{ total: number; active: number }>('/employees/count')
  return data
}

export const getEmployee = async (id: string) => {
  const { data } = await api.get<Employee>(`/employees/${id}`)
  return data
}

export const createEmployee = async (emp: Partial<Employee>) => {
  const { data } = await api.post<Employee>('/employees/', emp)
  return data
}

// ========== Organization ==========
export const getSites = async () => {
  const { data } = await api.get('/org/sites')
  return data
}

export const getDepartments = async (factoryId?: string) => {
  const { data } = await api.get('/org/departments', {
    params: factoryId ? { factory_id: factoryId } : {},
  })
  return data
}

// ========== Shifts ==========
export const getShifts = async () => {
  const { data } = await api.get('/shifts/')
  return data
}

export default api
