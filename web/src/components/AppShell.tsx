import {
  ClipboardCheck,
  FileUp,
  LayoutDashboard,
  List,
  LogOut,
  type LucideIcon,
  MoreHorizontal,
  Plus,
  Settings,
  Users,
} from 'lucide-react'
import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router'

import { useReviews } from '@/api/queries'
import { useSession } from '@/auth/session'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'

interface NavItem {
  to: string
  label: string
  icon: LucideIcon
  end?: boolean
  counter?: boolean
}

// On a phone the first four are in the bottom bar and the rest behind "Több" (supervisor, 2026-12-09:
// the scrolling top strip hid "Új tétel", "Importálás" and "Beállítások" with no hint).
const PRIMARY: NavItem[] = [
  { to: '/', label: 'Áttekintés', icon: LayoutDashboard, end: true },
  { to: '/esemenyek', label: 'Események', icon: List },
  { to: '/ellenorzes', label: 'Ellenőrzés', icon: ClipboardCheck, counter: true },
  { to: '/uj-tetel', label: 'Új tétel', icon: Plus },
]
const MORE: NavItem[] = [
  { to: '/importalas', label: 'Importálás', icon: FileUp },
  { to: '/beallitasok', label: 'Beállítások', icon: Settings },
]

const focusRing = 'focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none'

/**
 * The frame of every signed-in screen. Desktop (md and up): a side navigation with all six screens.
 * Phone: a bottom bar with the four everyday screens and a "Több" menu for the rest, and the signed-in
 * member and group kept in the header in a compact form.
 */
export function AppShell() {
  const { session, signOut } = useSession()
  const reviews = useReviews()
  const waiting = reviews.data?.length ?? 0

  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex h-14 items-center justify-between gap-2 border-b bg-card px-4">
        <span className="text-lg font-semibold">FinSync</span>
        <div className="flex min-w-0 items-center gap-2">
          {session && (
            <span
              className="flex min-w-0 items-center gap-1.5 rounded-full bg-muted px-2.5 py-1 text-xs text-muted-foreground sm:text-sm"
              title={`Bejelentkezve: ${session.user_id}, csoport: ${session.group_id}`}
            >
              <Users className="size-3.5 shrink-0" aria-hidden />
              <span className="sr-only">Bejelentkezve: </span>
              <span className="truncate">
                {session.user_id} · {session.group_id}
              </span>
            </span>
          )}
          <Button variant="ghost" size="sm" onClick={() => void signOut()} aria-label="Kijelentkezés">
            <LogOut />
            <span className="hidden sm:inline">Kijelentkezés</span>
          </Button>
        </div>
      </header>
      <div className="flex-1 md:flex">
        <nav
          aria-label="Fő navigáció"
          className="hidden border-r bg-card md:block md:min-h-[calc(100dvh-3.5rem)] md:w-56"
        >
          <ul className="flex flex-col gap-1 p-2">
            {[...PRIMARY, ...MORE].map((item) => (
              <li key={item.to}>
                <NavLink
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    cn(
                      'flex h-10 items-center gap-2 rounded-md px-3 text-sm whitespace-nowrap hover:bg-muted',
                      focusRing,
                      isActive && 'bg-accent font-medium text-accent-foreground',
                    )
                  }
                >
                  <item.icon className="size-4" aria-hidden />
                  {item.label}
                  {item.counter && <Counter waiting={waiting} className="ml-auto" />}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <main className="min-w-0 flex-1 p-4 md:p-6">
          <Outlet />
        </main>
      </div>
      <BottomNav waiting={waiting} />
    </div>
  )
}

function Counter({ waiting, className }: { waiting: number; className?: string }) {
  if (waiting === 0) return null
  return (
    <span
      className={cn('rounded-full bg-warning px-1.5 text-xs font-medium text-warning-foreground tabular-nums', className)}
    >
      <span className="sr-only">várakozó tétel: </span>
      {waiting}
    </span>
  )
}

const tabClass = (active: boolean) =>
  cn(
    'flex h-14 w-full flex-col items-center justify-center gap-0.5 rounded-md text-[11px] leading-tight',
    focusRing,
    active ? 'font-semibold text-primary' : 'text-muted-foreground',
  )

/** Phone navigation (below md): four tabs and "Több", which opens the remaining screens above the bar. */
function BottomNav({ waiting }: { waiting: number }) {
  const { pathname } = useLocation()
  // The menu belongs to the page it was opened on, so following one of its links closes it.
  const [openOn, setOpenOn] = useState<string | null>(null)
  const open = openOn === pathname
  const inMore = MORE.some((item) => pathname.startsWith(item.to))

  return (
    <nav
      aria-label="Mobil navigáció"
      // Sticky, not fixed: it stays at the bottom of the screen while scrolling, never covers the end of a
      // page, and sits after the content in a full-page screenshot.
      className="sticky bottom-0 z-40 border-t bg-card pb-[env(safe-area-inset-bottom)] md:hidden"
      onKeyDown={(event) => event.key === 'Escape' && setOpenOn(null)}
    >
      {open && (
        <>
          {/* A tap outside the menu closes it. */}
          <div className="fixed inset-0 -z-10 bg-foreground/10" aria-hidden onClick={() => setOpenOn(null)} />
          <ul id="more-menu" className="absolute right-2 bottom-full mb-2 w-56 rounded-lg border bg-card p-1 shadow-lg">
            {MORE.map((item) => (
              <li key={item.to}>
                <NavLink
                  to={item.to}
                  className={({ isActive }) =>
                    cn(
                      'flex h-11 items-center gap-2 rounded-md px-3 text-sm hover:bg-muted',
                      focusRing,
                      isActive && 'bg-accent font-medium text-accent-foreground',
                    )
                  }
                >
                  <item.icon className="size-4" aria-hidden />
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </>
      )}
      <ul className="grid grid-cols-5 gap-1 px-1">
        {PRIMARY.map((item) => (
          <li key={item.to}>
            <NavLink to={item.to} end={item.end} className={({ isActive }) => tabClass(isActive)}>
              <span className="relative">
                <item.icon className="size-5" aria-hidden />
                {item.counter && <Counter waiting={waiting} className="absolute -top-1.5 left-3.5" />}
              </span>
              {item.label}
            </NavLink>
          </li>
        ))}
        <li>
          <button
            type="button"
            className={tabClass(inMore || open)}
            aria-expanded={open}
            aria-controls="more-menu"
            onClick={() => setOpenOn(open ? null : pathname)}
          >
            <MoreHorizontal className="size-5" aria-hidden />
            Több
          </button>
        </li>
      </ul>
    </nav>
  )
}
