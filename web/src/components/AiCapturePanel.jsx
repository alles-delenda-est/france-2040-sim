// How much the result depends on the assumed link between reforms and France's share of AI gains:
// the selected band (AI on, borrowing) under each option, each against a reference with the same
// option. Hidden when no lever of the scenario moves the capture rate (all options identical).

import DocLink from './DocLink.jsx'
import { BAND_LABELS, crisisYears, fmt, fmtDebt, yearOf } from '../format.js'

export default function AiCapturePanel({ sensitivity, labels, defaultOption, band }) {
  if (!sensitivity || !labels) return null
  const ids = Object.keys(labels).filter((id) => sensitivity[id])
  const rates = ids.map((id) => sensitivity[id].capture_rate)
  if (ids.length < 2 || Math.max(...rates) - Math.min(...rates) < 1e-9) return null
  return (
    <section className="risk-premium" aria-labelledby="ai-capture-title">
      <h3 id="ai-capture-title">Sensibilité : les réformes accélèrent-elles les gains de l&apos;IA ?</h3>
      <p>
        Le modèle suppose que la France capte une partie seulement des gains de productivité de
        l&apos;IA, et que deux réformes (énergie et permis, protection de l&apos;emploi) augmentent
        cette part. <strong>Aucune source ne chiffre ce lien.</strong> Voici le résultat selon son
        ampleur supposée.
      </p>
      <div className="table-scroll">
        <table className="reference-table">
          <caption>Bande {BAND_LABELS[band] ?? band}, gains de l&apos;IA comptés, financement par emprunt</caption>
          <thead>
            <tr>
              <th scope="col">Effet supposé des réformes</th>
              <th scope="col">Part des gains captée</th>
              <th scope="col">Gain IA 2040, % PIB</th>
              <th scope="col">Solde 2040, % PIB</th>
              <th scope="col">Dette 2040, % PIB</th>
              <th scope="col">Dette 2056, % PIB</th>
              <th scope="col">Dette stabilisée</th>
              <th scope="col">Restructuration forcée</th>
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
                  <td>{fmt(s.ai_gain_2040_pct, 2)}</td>
                  <td>{fmt(y40?.balance_pct_gdp, 2)}</td>
                  <td>{fmtDebt(y40, s)}</td>
                  <td>{fmtDebt(yearOf(s, 2056), s)}</td>
                  <td>{typeof s.is_solvent_2056 === 'boolean' ? (s.is_solvent_2056 ? 'oui' : 'non') : '–'}</td>
                  <td>{crisisYears(s)}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <small className="muted-note">
        Seule la protection de l&apos;emploi a un appui direct : une législation plus stricte va avec une
        adoption plus faible de l&apos;IA (Canton, Commission européenne, 2026 ; association, pas
        causalité). Pour l&apos;énergie et les permis, le poids le plus élevé du modèle, nous
        n&apos;avons trouvé aucune étude directe. L&apos;assurance chômage n&apos;a plus de poids, faute
        d&apos;étude reliant l&apos;indemnisation à l&apos;adoption de l&apos;IA. La part captée sans réforme
        (72 %) est le rapport entre les gains attendus en France et aux États-Unis, calculé à partir
        d&apos;un graphique de l&apos;OCDE (62 à 82 %) ; elle pèse surtout sur l&apos;écart avec le statu quo. « Dette
        stabilisée » : déficit ≤ 3 % du PIB en 2056 et dette 2056 ≤ dette 2051 + 0,5 point, si toutes les économies prévues sont faites et
        sans aucune récession. Voir{' '}
        <DocLink file="AI_CAPTURE.md" />.
      </small>
    </section>
  )
}
