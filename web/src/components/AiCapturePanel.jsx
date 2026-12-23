// How much the result depends on the assumed link between reforms and France's share of AI gains:
// the central band (AI on, borrowing) under each option, each against a reference with the same
// option. Hidden when no lever of the scenario moves the capture rate (all options identical).

function fmt(v, digits = 1) {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '–'
  const r = Number(v.toFixed(digits))
  return (Object.is(r, -0) ? 0 : r).toLocaleString('fr-FR', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

const yearOf = (h, year) =>
  Array.isArray(h?.years) ? h.years.find((y) => y.year === year) ?? null : null

export default function AiCapturePanel({ sensitivity, labels, defaultOption }) {
  if (!sensitivity || !labels) return null
  const ids = Object.keys(labels).filter((id) => sensitivity[id])
  const rates = ids.map((id) => sensitivity[id].capture_rate)
  if (ids.length < 2 || Math.max(...rates) - Math.min(...rates) < 1e-9) return null
  return (
    <section className="risk-premium" aria-labelledby="ai-capture-title">
      <h3 id="ai-capture-title">Sensibilité : les réformes accélèrent-elles les gains de l&apos;IA ?</h3>
      <p>
        Le modèle suppose que la France capte une partie seulement des gains de productivité de
        l&apos;IA, et que certaines réformes (énergie et permis, protection de l&apos;emploi,
        assurance chômage) augmentent cette part. <strong>Aucune source ne chiffre ce lien.</strong>{' '}
        Voici le résultat selon son ampleur supposée.
      </p>
      <div className="table-scroll">
        <table className="reference-table">
          <caption>Bande centrale, IA active, financement par emprunt</caption>
          <thead>
            <tr>
              <th scope="col">Effet supposé des réformes</th>
              <th scope="col">Part des gains captée</th>
              <th scope="col">Gain IA 2040, % PIB</th>
              <th scope="col">Solde 2040, % PIB</th>
              <th scope="col">Dette 2040, % PIB</th>
              <th scope="col">Dette 2056, % PIB</th>
            </tr>
          </thead>
          <tbody>
            {ids.map((id) => {
              const s = sensitivity[id]
              const y40 = yearOf(s, 2040)
              return (
                <tr key={id} className={id === defaultOption ? 'is-default' : undefined}>
                  <th scope="row">
                    {labels[id]}
                    {id === defaultOption && ' — par défaut'}
                  </th>
                  <td>{fmt(100 * s.capture_rate, 0)} %</td>
                  <td>{fmt(s.ai_gain_2040_pct)}</td>
                  <td>{fmt(y40?.balance_pct_gdp)}</td>
                  <td>{fmt(y40?.debt_pct_gdp)}</td>
                  <td>{fmt(yearOf(s, 2056)?.debt_pct_gdp)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <small className="muted-note">
        Repères : Canton (Commission européenne, 2026), une protection de l&apos;emploi plus stricte va
        avec une adoption plus faible de l&apos;IA (association, pas causalité) ; FMI WP/25/67, la
        réglementation peut réduire les gains de plus de 30 %. Pour l&apos;assurance chômage, aucun
        appui direct trouvé. Voir docs/AI_CAPTURE.md.
      </small>
    </section>
  )
}
