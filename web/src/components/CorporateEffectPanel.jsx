// How much the result depends on the assumed effect of corporate and production taxes on GDP:
// the selected band (no AI gains, borrowing) under each size. Hidden when the package leaves them alone.

import DocLink from './DocLink.jsx'
import { BAND_LABELS, crisisYears, fmt, fmtDebt, yearOf } from '../format.js'

export default function CorporateEffectPanel({ sensitivity, labels, defaultOption, parameter, buildUp, band }) {
  if (!sensitivity || !labels) return null
  const ids = Object.keys(labels).filter((id) => sensitivity[id])
  if (ids.length < 2) return null
  const perPoint = parameter?.bounds
    ? { basse: parameter.bounds[0], centrale: parameter.value, haute: parameter.bounds[1] }
    : {}
  return (
    <section className="risk-premium" aria-labelledby="corporate-effect-title">
      <h3 id="corporate-effect-title">
        Sensibilité : combien rapporte une baisse de l&apos;impôt sur les sociétés ?
      </h3>
      <p>
        Les études s&apos;accordent sur le sens de l&apos;effet, pas sur son ampleur. Voici le résultat selon
        l&apos;effet retenu, pour chaque point de baisse (environ 2,6 Md€).
      </p>
      <div className="table-scroll">
        <table className="reference-table">
          <caption>Bande {BAND_LABELS[band] ?? band}, sans gains de l&apos;IA, financement par emprunt</caption>
          <thead>
            <tr>
              <th scope="col">Effet sur le PIB, par point</th>
              <th scope="col">Effet de cette mesure en 2040, % PIB</th>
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
                    {perPoint[id] !== undefined && ` : ${fmt(perPoint[id], 2)} %`}
                    {id === defaultOption && ' — valeur de cette bande'}
                  </th>
                  <td>{fmt(s.gdp_effect_2040_pct, 2)}</td>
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
        {buildUp?.value && (
          <>L&apos;effet commence un an après la réforme et n&apos;est complet qu&apos;au bout de {buildUp.value} ans ; le tableau montre ce qui est atteint en 2040. </>
        )}
        « Dette stabilisée » : si toutes les économies prévues sont faites et sans aucune récession. Une hausse
        coûterait autant de croissance qu&apos;une baisse en rapporte. Le modèle ne distingue pas
        l&apos;impôt sur les sociétés des impôts de production, dont l&apos;effet est encore moins bien connu.
        Études et calcul : <DocLink file="CORPORATE_TAX_EFFECT.md" />.
      </small>
    </section>
  )
}
