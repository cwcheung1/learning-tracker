'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { Chapter, SubjectDetail, getSubject, updateChapterPercent, createChapter } from '@/lib/api'

const STATUS_LABEL: Record<Chapter['status'], string> = {
  not_started: 'Not started',
  in_progress: 'In progress',
  done: 'Done',
}

const STATUS_COLOR: Record<Chapter['status'], string> = {
  not_started: 'text-white/40',
  in_progress: 'text-accent',
  done: 'text-emerald-400',
}

export default function SubjectPage({ params }: { params: { id: string } }) {
  const subjectId = Number(params.id)
  const [subject, setSubject] = useState<SubjectDetail | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [showAdd, setShowAdd] = useState(false)
  const [title, setTitle] = useState('')

  function refresh() {
    getSubject(subjectId).then(setSubject).catch((e) => setError(String(e)))
  }

  useEffect(refresh, [subjectId])

  async function handlePercent(chapter: Chapter, percent: number) {
    setSubject((prev) =>
      prev
        ? { ...prev, chapters: prev.chapters.map((c) => (c.id === chapter.id ? { ...c, percent } : c)) }
        : prev
    )
    try {
      await updateChapterPercent(chapter.id, percent)
      refresh()
    } catch (e) {
      setError(String(e))
    }
  }

  async function handleAddChapter(e: React.FormEvent) {
    e.preventDefault()
    if (!title.trim() || !subject) return
    try {
      const nextNumber = subject.chapters.length + 1
      await createChapter(subjectId, nextNumber, title.trim())
      setTitle('')
      setShowAdd(false)
      refresh()
    } catch (e) {
      setError(String(e))
    }
  }

  if (!subject) return <main>{error ?? 'Loading…'}</main>

  return (
    <main>
      <Link href="/" className="mb-4 inline-block text-sm text-white/50 hover:text-white">
        ← All subjects
      </Link>
      <header className="mb-6">
        <div className="mb-1 flex items-baseline justify-between">
          <h1 className="text-2xl font-semibold tracking-tight">{subject.name}</h1>
          <span className="text-sm text-white/60">{subject.progress_percent}% overall</span>
        </div>
        {subject.description && <p className="text-sm text-white/50">{subject.description}</p>}
      </header>

      {error && <p className="mb-4 text-sm text-red-400">{error}</p>}

      <div className="space-y-3">
        {subject.chapters.map((c) => (
          <div key={c.id} className="rounded-lg bg-surface p-4">
            <div className="mb-2 flex items-baseline justify-between">
              <span className="font-medium">
                {c.number}. {c.title}
              </span>
              <span className={`text-xs font-medium ${STATUS_COLOR[c.status]}`}>
                {STATUS_LABEL[c.status]}
              </span>
            </div>
            {c.description && <p className="mb-3 text-sm text-white/50">{c.description}</p>}
            <div className="flex items-center gap-3">
              <input
                type="range"
                min={0}
                max={100}
                step={5}
                value={c.percent}
                onChange={(e) => handlePercent(c, Number(e.target.value))}
                className="flex-1 accent-[#4f8dff]"
              />
              <span className="w-10 text-right text-sm text-white/60">{c.percent}%</span>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-6">
        {showAdd ? (
          <form onSubmit={handleAddChapter} className="flex gap-2 rounded-lg bg-surface p-3">
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Chapter title"
              className="flex-1 rounded-md bg-black/30 px-3 py-2 text-sm outline-none focus:ring-1 focus:ring-accent"
              autoFocus
            />
            <button type="submit" className="rounded-md bg-accent px-3 py-1.5 text-sm font-medium text-white">
              Add
            </button>
          </form>
        ) : (
          <button onClick={() => setShowAdd(true)} className="text-sm text-white/50 hover:text-white">
            + Add chapter
          </button>
        )}
      </div>
    </main>
  )
}
