// Links to the companion simulators, with what each one is for.

const SITES = [
  {
    href: 'https://budget-fr-sim-test.vercel.app',
    name: 'Simulateur budgétaire',
    role: 'modifier soi-même chaque impôt et chaque dépense, et voir le budget de l’État, de la Sécurité sociale et des collectivités',
  },
  {
    href: 'https://capi-model.vercel.app',
    name: 'CapiModel',
    role: 'le détail du passage des retraites à la capitalisation',
  },
  {
    href: 'https://lvt-shift.vercel.app',
    name: 'Pour une terre productive',
    role: 'déplacer l’impôt foncier du bâti vers le sol, à recettes inchangées',
  },
]

export default function OtherSimulators() {
  return (
    <nav className="risk-premium" aria-labelledby="other-simulators-title">
      <h3 id="other-simulators-title">Nos autres simulateurs</h3>
      <ul>
        {SITES.map((s) => (
          <li key={s.href}>
            <a href={s.href} target="_blank" rel="noopener noreferrer">
              {s.name}
            </a>{' '}
            : {s.role}.
          </li>
        ))}
      </ul>
      <small className="muted-note">
        Les hypothèses économiques communes viennent du simulateur budgétaire. Les deux modèles n&apos;ont pas
        encore la même trajectoire sans réforme : leurs niveaux de dette diffèrent.
      </small>
    </nav>
  )
}
