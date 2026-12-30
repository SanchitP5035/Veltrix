export type Row = Record<string, any>
export type Insight = { type: string; title: string; message: string; recommendation: string }
export interface Forecast {
  historical: { month: string; revenue: number }[]
  forecast: { month: string; predicted_revenue: number }[]
  metrics?: { MAE: number; R2: number; seasonal_baseline_MAE: number; test_months: number }
  error?: string | null
}
export interface DatasetResponse {
  status: string
  dataset_name: string
  rows: number
  columns: number
  mapping: Record<string, string>
  warnings: string[]
  errors?: string[]
  currency?: string
  kpis: Record<string, number | null>
  analytics: Record<string, Row[]>
  group_counts: Record<string, number>
  truncated: Record<string, boolean>
  repeat_customers: number | null
  discount_correlation: number | null
  insights: Insight[]
  forecasting: Forecast
  date_range: { start: string; end: string }
  preview: Row[]
}
export interface Source {
  file?: File
  demo: boolean
  mapping: Record<string, string>
  currency: string
  date_format: string
  discount_unit: string
}
export interface PageProps {
  dataset: DatasetResponse
}
export const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
export function sourceForm(source: Source) {
  const form = new FormData()
  if (source.file) form.append('file', source.file)
  form.append('demo', String(source.demo))
  form.append('mapping', JSON.stringify(source.mapping))
  form.append('currency', source.currency)
  form.append('date_format', source.date_format)
  form.append('discount_unit', source.discount_unit)
  return form
}
export async function apiFetch(path: string, options?: RequestInit) {
  const response = await fetch(API + path, options)
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(typeof error.detail === 'string' ? error.detail : 'Request failed: ' + response.status)
  }
  return response
}
