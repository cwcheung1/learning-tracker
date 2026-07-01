import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Learning Tracker',
  description: 'Subjects, chapters, and progress across everything I\'m learning.',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="mx-auto max-w-3xl px-4 py-8">{children}</div>
      </body>
    </html>
  )
}
