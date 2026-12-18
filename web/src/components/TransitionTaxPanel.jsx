// What a tax-financed pension transition asks of households: the rate, and who pays.
// Reads `transition_tax` from the exported floor run (prudent band, AI = 0).

const DECILES = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10']
const SHOW_YEARS = ['2027', '2030', '2040']

function fmt(v, digits = 1) {
  const r = Number(v.toFixed(digits))
  return (Object.is(r, -0) ? 0 : r).toLocaleString('fr-FR', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

export default function TransitionTaxPanel({ tax }) {
  if (!tax || !Array.isArray(tax.years)) return null
  const pointsIn = (y) => {
    const i = tax.years.indexOf(Number(y))
    return i >= 0 ? tax.points_by_year[i] : null
  }
  const years = SHOW_YEARS.filter((y) => tax.incidence_pct_income_by_decile?.[y])
  const beyond = tax.years_beyond_validated_range ?? []
  const isVat = tax.kind === 'tva'
  return (
    <section className="transition-tax" aria-labelledby="transition-tax-title">
      <h3 id="transition-tax-title">Ce que l&apos;impôt de transition demande : {tax.label}</h3>
      <p>
        Hausse de taux nécessaire :{' '}
        {years.map((y, k) => (
          <span key={y}>
            {k > 0 && ' · '}
            <strong>{fmt(pointsIn(y))} pt</strong> en {y}
          </span>
        ))}
        . Elle diminue à mesure que les prélèvements sur les fonds de capitalisation montent en charge.
      </p>
      {beyond.length > 0 && (
        <p className="transition-tax-warning" role="note">
          ⚠️ De {beyond[0]} à {beyond[beyond.length - 1]}, la hausse dépasse {fmt(tax.validated_max_pts, 0)} points :
          les élasticités (fraude, emploi, prix) sont extrapolées très loin des hausses observées. Les
          résultats de ces années sont indicatifs.
        </p>
      )}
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
          {years.map((y) => (
            <tr key={y}>
              <th scope="row">{y}</th>
              {tax.incidence_pct_income_by_decile[y].map((v, i) => (
                <td key={DECILES[i]}>{fmt(v)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <small className="muted-note">
        {isVat
          ? "TVA : régressive (les ménages modestes consomment une plus grande part de leur revenu) et payée aussi par les retraités. Elle fait monter les prix ; la revalorisation des pensions et prestations indexées en reprend environ 20 % à partir de la 2e année (estimation, confiance faible), ce qui exige un taux plus élevé et atténue l'effort des retraités et allocataires par rapport à ce tableau. Coût de long terme : −0,12 % de PIB par point."
          : "CSG (toutes assiettes : revenus d'activité, retraites et chômage, capital) : quasi nulle pour les deux premiers déciles, à peu près proportionnelle au-delà. Pas d'effet sur les prix. Coût de long terme plus élevé par point (−0,24 % de PIB), mais un point de CSG rapporte plus du double d'un point de TVA."}{' '}
        Sources : microsimulation policyengine-fr (incidence), budget_fr_sim_test (rendements,
        élasticités) — voir docs/TRANSITION_TAX_FINANCING.md.
      </small>
    </section>
  )
}
