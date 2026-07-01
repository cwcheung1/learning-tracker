'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Subject, ProgressSummary, listSubjects, getSummary, createSubject } from '@/lib/api'

function ProgressBar({ percent }: { percent: number }) {
  return (
    <div className="h-2 w-full rounded-full bg-black/30">
      <div
        className="h-2 rounded-full bg-accent transition-all"
        style={{ width: `${Math.min(100, Math.max(0, percent))}%` }}
      />
    </div>
  )
}

export default function DashboardPage() {
  const [subjects, setSubjects] = useState<Subject[] | null>(null)
  const [summary, setSummary] = useState<ProgressSummary | null>(null)
  const [showAdd, setShowAdd] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [error, setError] = useState<string | null>(null)

  function refresh() {
    listSubjects().then(setSubjects).catch((e) => setError(String(e)))
    getSummary().then(setSummary).catch((e) => setError(String(e)))
  }

  useEffect(refresh, [])

  async function handleAdd(e: React.FormEvent) {
    e.preventDefault()
    if (!name.trim()) return
    try {
      await createSubject(name.trim(), description.trim())
      setName('')
      setDescription('')
      setShowAdd(false)
      refresh()
    } catch (e) {
      setError(String(e))
    }
  }

  return (
    <main>
      <header className="mb-8 flex items-baseline justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Learning Tracker</h1>
        <button
          onClick={() => setShowAdd((v) => !v)}
          className="rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white hover:opacity-90"
        >
          + Subject
        </button>
      </header>

      {error && <p className="mb-4 text-sm text-red-400">{error}</p>}

      {summary && (
        <div className="mb-8 grid grid-cols-4 gap-3">
          <Stat label="Subjects" value={summary.subjects_count} />
          <Stat label="Chapters done" value={`${summary.chapters_done}/${summary.chapters_total}`} />
          <Stat label="Overall" value={`${summary.overall_percent}%`} />
          <Stat label="Total XP" value={summary.total_xp} />
        </div>
      )}

      {showAdd && (
        <form onSubmit={handleAdd} className="mb-6 space-y-2 rounded-lg bg-surface p-4">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Subject name (e.g. Kubernetes)"
            className="w-full rounded-md bg-black/30 px-3 py-2 text-sm outline-none focus:ring-1 focus:ring-accent"
            autoFocus
          />
          <input
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Description (optional)"
            className="w-full rounded-md bg-black/30 px-3 py-2 text-sm outline-none focus:ring-1 focus:ring-accent"
          />
          <button type="submit" className="rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white">
            Create
          </button>
        </form>
      )}

      <div className="space-y-3">
        {subjects?.map((s) => (
          <Link
            key={s.id}
            href={`/subjects/${s.id}`}
            className="block rounded-lg bg-surface p-4 hover:bg-surface/80"
          >
            <div className="mb-1 flex items-baseline justify-between">
              <span className="font-medium">{s.name}</span>
              <span className="text-sm text-white/60">
                {s.chapters_done}/{s.chapters_total} chapters · {s.progress_percent}%
              </span>
            </div>
            {s.description && <p className="mb-2 text-sm text-white/50">{s.description}</p>}
            <ProgressBar percent={s.progress_percent} />
          </Link>
        ))}
        {subjects?.length === 0 && (
          <p className="text-sm text-white/50">No subjects yet — add one to get started.</p>
        )}
      </div>
    </main>
  )
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-lg bg-surface p-3 text-center">
      <div className="text-lg font-semibold">{value}</div>
      <div className="text-xs text-white/50">{label}</div>
    </div>
  )
}
