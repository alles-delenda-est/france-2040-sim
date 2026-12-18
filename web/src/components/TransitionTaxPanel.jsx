// What a tax-financed pension transition asks of households: the rate, and who pays.
// Reads `transition_tax` from the exported run for the selected band. Every number shown comes
// from the export (including the parameters), so the text cannot drift from the model.

const DECILES = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10']
const SHOW_YEARS = ['2027', '2030', '2040']
const BAND_LABELS = { prudent: 'prudente', central: 'centrale', ambitieux: 'ambitieuse' }

function fmt(v, digits = 1) {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '–'
  const r = Number(v.toFixed(digits))
  return (Object.is(r, -0) ? 0 : r).toLocaleString('fr-FR', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

// [2027, 2028, 2029, 2033, 2034] -> "2027–2029, 2033–2034"
function yearRanges(years) {
  const out = []
  for (const y of years) {
    const last = out[out.length - 1]
    if (last && y === last[1] + 1) last[1] = y
    else out.push([y, y])
  }
  return out.map(([a, b]) => (a === b ? `${a}` : `${a}–${b}`)).join(', ')
}

export default function TransitionTaxPanel({ tax, bandLabel }) {
  if (!tax || !Array.isArray(tax.years) || !Array.isArray(tax.points_by_year)) return null
  const pointsIn = (y) => {
    const i = tax.years.indexOf(Number(y))
    return i >= 0 ? tax.points_by_year[i] : null
  }
  const years = SHOW_YEARS.filter((y) => tax.incidence_pct_income_by_decile?.[y])
  const beyond = tax.years_beyond_validated_range ?? []
  const p = tax.params ?? {}
  const isVat = tax.kind === 'tva'
  const pct = (share) => fmt(100 * share, 0)
  return (
    <section className="transition-tax" aria-labelledby="transition-tax-title">
      <h3 id="transition-tax-title">Ce que l&apos;impôt de transition demande : {tax.label}</h3>
      <p>
        Hausse de taux nécessaire (fourchette {BAND_LABELS[bandLabel] ?? bandLabel}) :{' '}
        {years.map((y, k) => (
          <span key={y}>
            {k > 0 && ' · '}
            <strong>{fmt(pointsIn(y))} pt</strong> en {y}
          </span>
        ))}
        . Un point rapporte {fmt(p.yield_md_per_pt_2025)} Md€ (euros 2025).
      </p>
      {beyond.length > 0 && (
        <p className="transition-tax-warning" role="note">
          <span aria-hidden="true">⚠️ </span>
          Années {yearRanges(beyond)} : la hausse dépasse {fmt(tax.validated_max_pts, 0)} points. Les
          élasticités (fraude, emploi, prix) sont extrapolées linéairement, très loin des hausses
          jamais observées : ces résultats sont indicatifs, et l&apos;effort par décile n&apos;est pas
          affiché pour ces années.
        </p>
      )}
      <div className="table-scroll">
        <table className="reference-table">
          <caption>Effort par décile de niveau de vie, en % du revenu disponible (effet statique)</caption>
          <thead>
            <tr>
              <th scope="col">Année</th>
              {DECILES.map((d) => (
                <th key={d} scope="col">
                  {d}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {years.map((y) => {
              const hidden = beyond.includes(Number(y))
              return (
                <tr key={y}>
                  <th scope="row">{y}</th>
                  {tax.incidence_pct_income_by_decile[y].map((v, i) => (
                    <td key={DECILES[i]} title={hidden ? 'Hors du domaine validé' : undefined}>
                      {hidden ? '—' : fmt(v)}
                    </td>
                  ))}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <small className="muted-note">
        {isVat
          ? `TVA : régressive (les ménages modestes consomment une plus grande part de leur revenu) et payée aussi par les retraités. Elle fait monter les prix ; la revalorisation des pensions et prestations indexées en reprend environ ${pct(p.indexation_clawback_share)} % à partir de la 2e année (estimation, confiance faible), ce qui exige un taux plus élevé et atténue l'effort des retraités et allocataires par rapport à ce tableau.`
          : "CSG (toutes assiettes : revenus d'activité, retraites et chômage, capital) : très faible pour les deux premiers déciles, croissante jusqu'au 4e, puis à peu près proportionnelle au revenu. Pas d'effet sur les prix."}{' '}
        Fuite (fraude, évitement) : {pct(p.leakage_share)} % du rendement. Coût de long terme :{' '}
        {fmt(p.sigma_gdp_pct_per_pt, 2)} % de PIB par point, atteint progressivement en 5 ans. Sources :
        microsimulation policyengine-fr (incidence), budget_fr_sim_test (rendements, élasticités) —
        voir docs/TRANSITION_TAX_FINANCING.md.
      </small>
    </section>
  )
}
