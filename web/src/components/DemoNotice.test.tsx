import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { DEMO_EXPORT_URL, isDemo } from '@/lib/demo'

import { DemoNotice } from './DemoNotice'

describe('DemoNotice (live demo, W1)', () => {
  afterEach(() => vi.unstubAllEnvs())

  it('fills in the made-up sign-in details and links the demo export', async () => {
    const onPick = vi.fn()
    render(<DemoNotice onPick={onPick} />)

    await userEvent.click(screen.getByRole('button', { name: /balint/ }))
    expect(onPick).toHaveBeenCalledWith('balint', 'finsync-demo-2026')
    expect(screen.getByRole('link', { name: /Minta banki export/ })).toHaveAttribute('href', DEMO_EXPORT_URL)
    expect(screen.getByText(/visszaáll a kiinduló állapotra/)).toBeInTheDocument()
  })

  it('is on only in the demo build', () => {
    vi.stubEnv('VITE_FINSYNC_DEMO', '')
    expect(isDemo()).toBe(false)
    vi.stubEnv('VITE_FINSYNC_DEMO', '1')
    expect(isDemo()).toBe(true)
  })
})
