// How much the result depends on the sovereign risk premium: the very pessimistic case (AI = 0,
// borrowing, default reference) under each preset, each against a reference with the same
// premium. The default preset is highlighted.

import DocLink from './DocLink.jsx'

function fmt(v, digits = 1) {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '–'
  const r = Number(v.toFixed(digits))
  return (Object.is(r, -0) ? 0 : r).toLocaleString('fr-FR', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

const last = (h) => (Array.isArray(h?.years) && h.years.length ? h.years[h.years.length - 1] : null)

export default function RiskPremiumPanel({ sensitivity, presets, defaultPreset, debtMaxPct }) {
  if (!sensitivity || !presets) return null
  const ids = Object.keys(presets).filter((id) => sensitivity[id])
  if (!ids.length) return null
  const none = last(sensitivity.aucune)
  const def = last(sensitivity[defaultPreset])
  const premiumEffect = none && def ? def.debt_pct_gdp - none.debt_pct_gdp : null
  return (
    <section className="risk-premium" aria-labelledby="risk-premium-title">
      <h3 id="risk-premium-title">Sensibilité à la prime de risque souveraine</h3>
      <p>
        Quand la dette monte, les marchés exigent un taux plus élevé sur les nouveaux emprunts. Hypothèse
        retenue par défaut : {presets[defaultPreset] ?? defaultPreset}, au-delà du niveau de dette de fin
        2025.
        {premiumEffect !== null && (
          <>
            {' '}
            Pour ce scénario financé par emprunt, la prime explique{' '}
            <strong>{fmt(premiumEffect, 0)} points de PIB</strong> de dette en 2056.
          </>
        )}
      </p>
      <div className="table-scroll">
        <table className="reference-table">
          <caption>Scénario très pessimiste (sans IA, financement par emprunt), 2056</caption>
          <thead>
            <tr>
              <th scope="col">Hypothèse de prime</th>
              <th scope="col">Solde, % PIB</th>
              <th scope="col">Dette, % PIB</th>
              <th scope="col">Prime maximale</th>
              <th scope="col">
                {Number.isFinite(debtMaxPct)
                  ? `Dette > ${fmt(debtMaxPct, 0)} % du PIB dès`
                  : 'Hors domaine d’estimation dès'}
              </th>
            </tr>
          </thead>
          <tbody>
            {ids.map((id) => {
              const s = sensitivity[id]
              const y = last(s)
              return (
                <tr key={id} className={id === defaultPreset ? 'is-default' : undefined}>
                  <th scope="row">
                    {presets[id]}
                    {id === defaultPreset && ' — par défaut'}
                  </th>
                  <td>{fmt(y?.balance_pct_gdp)}</td>
                  <td>{fmt(y?.debt_pct_gdp, 0)}</td>
                  <td>{fmt(s.max_premium_bp, 0)} pb</td>
                  <td>{s.first_year_beyond_empirical_range ?? '—'}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <small className="muted-note">
        Sources : Pamies, Carnot &amp; Patarau (2021), « proche de 3 pb » ; CBO, FMI : 2 à 3 pb ; test
        de stress de la Commission : 6 pb. Pas de plafond : nous n&apos;avons trouvé aucune source qui en
        justifie un, et le bouclier de la BCE (TPI) est conditionnel au respect du cadre budgétaire
        européen ; on ne peut pas supposer qu&apos;il plafonnerait les taux français. Au-delà du seuil
        indiqué, ces pentes sont extrapolées hors de l&apos;échantillon d&apos;estimation. Voir{' '}
        <DocLink file="RISK_PREMIUM.md" />.
      </small>
    </section>
  )
}
