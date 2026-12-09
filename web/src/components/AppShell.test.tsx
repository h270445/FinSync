import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { Session } from '@/api/client'
import { SessionProvider } from '@/auth/session'

import { AppShell } from './AppShell'

const SESSION: Session = {
  user_id: 'anna',
  group_id: 'lakas',
  expires_at: '2026-11-12T22:00:00+00:00',
  csrf_token: 'c'.repeat(64),
}

function renderShell(address = '/') {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (request: Request) => {
      if (request.url.endsWith('/v1/session')) return Response.json(SESSION)
      return Response.json({ reviews: [{}, {}] })
    }),
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <SessionProvider>
        <MemoryRouter initialEntries={[address]}>
          <Routes>
            <Route element={<AppShell />}>
              <Route index element={<p>Áttekintés oldal</p>} />
              <Route path="importalas" element={<p>Importálás oldal</p>} />
              <Route path="beallitasok" element={<p>Beállítások oldal</p>} />
            </Route>
          </Routes>
        </MemoryRouter>
      </SessionProvider>
    </QueryClientProvider>,
  )
}

afterEach(() => vi.unstubAllGlobals())

describe('AppShell on a phone (supervisor, 2026-12-09)', () => {
  it('shows the signed-in member and group in the header', async () => {
    renderShell()
    expect(await screen.findByText('anna · lakas')).toBeInTheDocument()
  })

  it('has four tabs and a "Több" menu with the other screens, closed after following a link', async () => {
    renderShell()
    const nav = await screen.findByRole('navigation', { name: 'Mobil navigáció' })
    for (const name of ['Áttekintés', 'Események', 'Új tétel']) expect(within(nav).getByRole('link', { name })).toBeInTheDocument()
    expect(await within(nav).findByText('2')).toBeInTheDocument()
    expect(within(nav).getByRole('link', { name: /Ellenőrzés/ })).toHaveTextContent('várakozó tétel: 2')
    expect(within(nav).queryByRole('link', { name: 'Importálás' })).not.toBeInTheDocument()

    const more = within(nav).getByRole('button', { name: 'Több' })
    expect(more).toHaveAttribute('aria-expanded', 'false')
    await userEvent.click(more)
    expect(more).toHaveAttribute('aria-expanded', 'true')
    await userEvent.click(within(nav).getByRole('link', { name: 'Beállítások' }))

    expect(screen.getByText('Beállítások oldal')).toBeInTheDocument()
    expect(within(nav).queryByRole('link', { name: 'Beállítások' })).not.toBeInTheDocument()
    expect(more).toHaveAttribute('aria-expanded', 'false')
  })

  it('closes the menu with Escape', async () => {
    renderShell('/importalas')
    const nav = await screen.findByRole('navigation', { name: 'Mobil navigáció' })
    await userEvent.click(within(nav).getByRole('button', { name: 'Több' }))
    expect(within(nav).getByRole('link', { name: 'Importálás' })).toHaveAttribute('aria-current', 'page')
    await userEvent.keyboard('{Escape}')
    expect(within(nav).queryByRole('link', { name: 'Importálás' })).not.toBeInTheDocument()
  })
})
