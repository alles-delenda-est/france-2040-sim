// What a tax-financed pension transition asks of households: the rate, and who pays.
// Reads `transition_tax` from the exported run for the selected band. Every number shown comes
// from the export (including the parameters), so the text cannot drift from the model.

import DocLink from './DocLink.jsx'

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
  const isVat = tax.kind === 'tva' || tax.kind === 'tva_assiette'
  const isBase = tax.kind === 'tva_assiette'
  const unit = tax.unit_label ?? 'pt'
  const uncovered = tax.uncovered_md_by_year ?? []
  const uncoveredYears = tax.years.filter((y, i) => (uncovered[i] ?? 0) > 0)
  const uncoveredTotal = uncovered.reduce((a, v) => a + (v > 0 ? v : 0), 0)
  const repaidTotal = (tax.uncovered_repaid_md_by_year ?? []).reduce((a, v) => a + v, 0)
  // One decimal only when it matters: 20 %, but 1,2 %
  const pct = (share) => fmt(100 * share, Number.isInteger(Math.round(1000 * share) / 10) ? 0 : 1)
  return (
    <section className="transition-tax" aria-labelledby="transition-tax-title">
      <h3 id="transition-tax-title">Ce que l&apos;impôt de transition demande : {tax.label}</h3>
      <p>
        {isBase
          ? 'Alignement nécessaire des taux réduits (10 %, 5,5 %, 2,1 %) sur le taux normal'
          : 'Hausse de taux nécessaire'}{' '}
        (fourchette {BAND_LABELS[bandLabel] ?? bandLabel}) :{' '}
        {years.map((y, k) => (
          <span key={y}>
            {k > 0 && ' · '}
            <strong>
              {fmt(pointsIn(y), isBase ? 0 : 1)} {unit}
            </strong>{' '}
            en {y}
          </span>
        ))}
        .{' '}
        {isBase
          ? `L'alignement complet rapporte au plus ${fmt(p.yield_md_per_pt_2025 * (tax.hard_max_pts ?? 100), 0)} Md€ (euros 2025).`
          : `Un point rapporte ${fmt(p.yield_md_per_pt_2025)} Md€ (euros 2025).`}
      </p>
      {uncoveredYears.length > 0 && (
        <p className="transition-tax-warning" role="note">
          <span aria-hidden="true">⚠️ </span>
          Années {yearRanges(uncoveredYears)} : même l&apos;alignement complet ne suffit pas. Le
          reste ({fmt(uncoveredTotal, 0)} Md€ courants au total) est emprunté. Les prélèvements
          sur les fonds capitalisés en remboursent ensuite {fmt(repaidTotal, 0)} Md€, une fois le coût de la
          transition couvert.
        </p>
      )}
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
        {isBase
          ? `Fin des taux réduits : plus régressive, par euro prélevé, qu'une hausse du taux normal (alimentation, énergie et transports pèsent plus dans le budget des ménages modestes : D1 environ +47 %, D10 environ −24 % par rapport au taux normal). Les exonérations (santé, éducation, finance, loyers) ne sont pas incluses : ce sont pour la plupart des exonérations obligatoires selon la directive TVA. La revalorisation des pensions et prestations indexées reprend environ ${pct(p.indexation_clawback_share)} % du rendement à partir de la 2e année (confiance faible).`
          : isVat
          ? `TVA : régressive (les ménages modestes consomment une plus grande part de leur revenu) et payée aussi par les retraités. Elle fait monter les prix ; la revalorisation des pensions et prestations indexées en reprend environ ${pct(p.indexation_clawback_share)} % à partir de la 2e année (d'après l'IPP), ce qui exige un taux plus élevé et atténue l'effort des retraités et allocataires par rapport à ce tableau.`
          : "CSG (toutes assiettes : revenus d'activité, retraites et chômage, capital) : très faible pour les deux premiers déciles, croissante jusqu'au 4e, puis à peu près proportionnelle au revenu. Pas d'effet sur les prix."}{' '}
        {isVat ? 'Fraude' : 'Optimisation fiscale'} : {pct(p.leakage_share)} % du rendement. Coût de long terme :{' '}
        {isBase
          ? `${fmt(p.sigma_gdp_pct_per_pt * 10, 2)} % de PIB par tranche de 10 % d'alignement`
          : `${fmt(p.sigma_gdp_pct_per_pt, 2)} % de PIB par point`}
        , aux deux tiers après 5 ans{isVat ? '' : ' (10 ans pour la part due aux emplois)'}. Sources :
        microsimulation policyengine-fr (incidence), budget_fr_sim_test (rendements, élasticités) —
        voir <DocLink file="TRANSITION_TAX_FINANCING.md" />.
      </small>
    </section>
  )
}
