// How much the result depends on interest rates: the selected band (no AI gains, borrowing) under
// other rates before the premium, then under other premiums. Each is measured against no reform
// under the same assumption. The defaults are highlighted.

import DocLink from './DocLink.jsx'
import { BAND_LABELS, crisisYears, fmt, fmtDebt, yearOf } from '../format.js'

export default function RiskPremiumPanel(props) {
  const { premiums, baseRates, baseRatePct, presets, defaultPreset, limits, debtMaxPct, band } = props
  const usual = premiums?.[defaultPreset]
  if (!usual || !presets || !baseRates || !limits) return null
  const rates = [...Object.entries(baseRates), [String(baseRatePct), usual]].sort(
    (a, b) => Number(a[0]) - Number(b[0]),
  )
  const groups = [
    {
      title: 'Taux des nouveaux emprunts avant la prime (prime centrale)',
      rows: rates.map(([r, s]) => ({ id: r, label: `${fmt(Number(r), 2)} %`, s, isDefault: s === usual })),
    },
    {
      title: `Prime de risque (taux de ${fmt(baseRatePct, 2)} % avant la prime)`,
      rows: Object.keys(presets)
        .filter((id) => premiums[id])
        .map((id) => ({ id, label: presets[id], s: premiums[id], isDefault: id === defaultPreset })),
    },
  ]
  return (
    <section className="risk-premium" aria-labelledby="risk-premium-title">
      <h3 id="risk-premium-title">Sensibilité aux taux d&apos;intérêt, et moment où les prêteurs s&apos;arrêtent</h3>
      <p>
        L&apos;État emprunte à {fmt(baseRatePct, 1)} %, plus une prime qui monte avec la dette. Le modèle suppose
        une <strong>restructuration forcée</strong>, c&apos;est-à-dire que l&apos;État ne peut plus emprunter et doit
        renégocier sa dette, quand la dette dépasse {fmt(limits.debt_pct_gdp, 0)} % du PIB ou quand les nouveaux
        emprunts coûtent {fmt(limits.new_debt_rate_pct, 1)} %. Il ne donne plus de chiffre de dette après cette
        date.
      </p>
      <div className="table-scroll">
        <table className="reference-table">
          <caption>Bande {BAND_LABELS[band] ?? band}, sans gains de l&apos;IA, financement par emprunt</caption>
          <thead>
            <tr>
              <th scope="col">Hypothèse</th>
              <th scope="col">Dette 2040, % PIB</th>
              <th scope="col">Dette 2056, % PIB</th>
              <th scope="col">Taux le plus élevé</th>
              <th scope="col">Dette &gt; {fmt(debtMaxPct, 0)} % du PIB dès</th>
              <th scope="col">Restructuration forcée</th>
            </tr>
          </thead>
          {groups.map((g) => (
            <tbody key={g.title}>
              <tr>
                <th scope="rowgroup" colSpan={6} style={{ textAlign: 'left' }}>
                  {g.title}
                </th>
              </tr>
              {g.rows.map(({ id, label, s, isDefault }) => (
                <tr key={id} className={isDefault ? 'is-default' : undefined}>
                  <th scope="row">
                    {label}
                    {isDefault && ' — par défaut'}
                  </th>
                  <td>{fmtDebt(yearOf(s, 2040), s, 0)}</td>
                  <td>{fmtDebt(yearOf(s, 2056), s, 0)}</td>
                  <td>{fmt(s.max_new_debt_rate_pct, 2)} %</td>
                  <td>{s.first_year_beyond_empirical_range ?? '—'}</td>
                  <td>{crisisYears(s)}</td>
                </tr>
              ))}
            </tbody>
          ))}
        </table>
      </div>
      <small className="muted-note">
        Les seuils de restructuration et la ligne « panique des marchés » sont des choix, communs avec le
        simulateur de budget et CapiModel, pas des estimations : aucune étude ne fixe la date d&apos;une crise.
        Sources de la prime : Pamies, Carnot &amp; Patarau (2021), « proche de 3 pb » ; CBO, FMI : 2 à 3 pb ; test
        de stress de la Commission : 6 pb. Le bouclier de la BCE (TPI) est conditionnel au respect du cadre
        budgétaire européen ; on ne peut pas supposer qu&apos;il plafonnerait les taux français. Au-delà de{' '}
        {fmt(debtMaxPct, 0)} % du PIB, ces pentes sont extrapolées hors de l&apos;échantillon d&apos;estimation. Voir{' '}
        <DocLink file="RISK_PREMIUM.md" />.
      </small>
    </section>
  )
}
