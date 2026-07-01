const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:19000'

export type ChapterStatus = 'not_started' | 'in_progress' | 'done'

export type Chapter = {
  id: number
  subject_id: number
  number: number
  title: string
  description: string | null
  percent: number
  status: ChapterStatus
  updated_at: string
}

export type Subject = {
  id: number
  name: string
  description: string | null
  created_at: string
  chapters_total: number
  chapters_done: number
  progress_percent: number
}

export type SubjectDetail = Subject & { chapters: Chapter[] }

export type ProgressSummary = {
  subjects_count: number
  chapters_total: number
  chapters_done: number
  overall_percent: number
  total_xp: number
}

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    cache: 'no-store',
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  })
  if (!res.ok) throw new Error(`${init?.method ?? 'GET'} ${path} failed: ${res.status}`)
  if (res.status === 204) return undefined as T
  return res.json()
}

export const listSubjects = () => api<Subject[]>('/subjects')
export const getSubject = (id: number) => api<SubjectDetail>(`/subjects/${id}`)
export const getSummary = () => api<ProgressSummary>('/progress/summary')

export const createSubject = (name: string, description: string) =>
  api<Subject>('/subjects', { method: 'POST', body: JSON.stringify({ name, description }) })

export const createChapter = (subjectId: number, number: number, title: string) =>
  api<Chapter>(`/subjects/${subjectId}/chapters`, {
    method: 'POST',
    body: JSON.stringify({ number, title }),
  })

export const updateChapterPercent = (chapterId: number, percent: number) =>
  api<Chapter>(`/chapters/${chapterId}`, { method: 'PATCH', body: JSON.stringify({ percent }) })
