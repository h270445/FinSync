import { ChevronDown } from 'lucide-react'
import { useState } from 'react'

import { cn } from '@/lib/utils'

/** Below this width (Tailwind `md`) the W8 sections start closed. */
const WIDE = '(min-width: 768px)'

function startsOpen(id: string): boolean {
  if (typeof window === 'undefined') return true
  if (window.location.hash === `#${id}`) return true
  // jsdom and old browsers have no matchMedia: show everything, as on a desktop.
  return window.matchMedia?.(WIDE).matches ?? true
}

/**
 * One collapsible block of the W8 settings page (supervisor, 2026-12-09: five open blocks made a very
 * long scroll on a phone). A native <details>, so it opens with the keyboard and screen readers announce
 * it without extra code. Open on a desktop, closed on a phone; a link to `/beallitasok#<id>` opens it.
 */
export function SettingsSection({
  id,
  title,
  description,
  className,
  children,
}: {
  id: string
  title: string
  description: React.ReactNode
  className?: string
  children: React.ReactNode
}) {
  const [open, setOpen] = useState(() => startsOpen(id))
  return (
    <details
      id={id}
      open={open}
      onToggle={(event) => setOpen(event.currentTarget.open)}
      className="group/section scroll-mt-4 rounded-xl bg-card text-sm text-card-foreground ring-1 ring-foreground/10"
    >
      <summary
        className={cn(
          'flex min-h-12 cursor-pointer list-none items-center gap-2 rounded-xl px-4 py-3 [&::-webkit-details-marker]:hidden',
          'hover:bg-muted/50 focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none',
        )}
      >
        <h2 className="flex-1 text-base leading-snug font-medium">{title}</h2>
        <ChevronDown
          className="size-4 shrink-0 text-muted-foreground transition-transform group-open/section:rotate-180"
          aria-hidden
        />
      </summary>
      <div className={cn('space-y-4 px-4 pb-4', className)}>
        <p className="text-sm text-muted-foreground">{description}</p>
        {children}
      </div>
    </details>
  )
}
