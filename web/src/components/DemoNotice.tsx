import { Button } from '@/components/ui/button'
import { DEMO_EXPORT_URL, DEMO_GUIDE_URL, DEMO_PASSWORD } from '@/lib/demo'

const MEMBERS = [
  { login: 'anna', role: 'adminisztrátor' },
  { login: 'balint', role: 'tag' },
] as const

/** W1 in the live demo: the public, made-up sign-in details, with a button that fills them in. */
export function DemoNotice({ onPick }: { onPick: (login: string, password: string) => void }) {
  return (
    <section aria-labelledby="demo-title" className="space-y-3 rounded-lg border border-dashed bg-muted/40 p-3 text-sm">
      <h2 id="demo-title" className="font-medium">
        Élő demó, kitalált adatokkal
      </h2>
      <p className="text-muted-foreground">
        Jelszó mindkét tagnak: <code className="font-mono text-foreground">{DEMO_PASSWORD}</code>. A demó minden
        éjjel és minden újraindulásnál visszaáll a kiinduló állapotra, és amit közben módosítasz, azt a többi
        látogató is látja.
      </p>
      <div className="flex flex-wrap gap-2">
        {MEMBERS.map(({ login, role }) => (
          <Button key={login} type="button" variant="outline" size="sm" onClick={() => onPick(login, DEMO_PASSWORD)}>
            Kitöltés: {login} ({role})
          </Button>
        ))}
      </div>
      <p className="text-muted-foreground">
        <a className="underline underline-offset-3" href={DEMO_EXPORT_URL} download>
          Minta banki export (CSV)
        </a>{' '}
        az Importálás képernyőhöz ·{' '}
        <a className="underline underline-offset-3" href={DEMO_GUIDE_URL} target="_blank" rel="noreferrer">
          A bemutató lépései (angolul)
        </a>
      </p>
    </section>
  )
}
