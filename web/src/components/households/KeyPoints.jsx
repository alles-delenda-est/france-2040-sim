// What a reader should not miss, said first: who loses, who gains, and what it is compared with.

import { fmt } from '../../format.js'
import { groupLabel, hidden } from './data.js'

const share = (v) => (v > 0 && v < 1 ? 'Moins de 1' : fmt(v, 0))

export default function KeyPoints({ result, year, refStop, run }) {
  const tenths = result.by_tenth.filter((r) => /^D\d+$/.test(r.id) && !hidden(r))
  const losing = tenths.filter((r) => r.change_pct <= -0.05).length
  const winning = tenths.filter((r) => r.change_pct >= 0.05).length
  const top = result.by_tenth.find((r) => r.id === 'top_0_1')
  const debt = run.path.find((r) => r.year === year)?.debt_pct_gdp
  return (
    <div className="panel-card hh-part hh-key-points">
      <h3>À retenir, en {year}</h3>
      <ul>
        <li>
          <strong>{share(result.lose_pct)}&nbsp;% des habitants perdent</strong> plus de 1&nbsp;% de niveau de vie
          par rapport à la même année sans réforme. {share(result.gain_pct)}&nbsp;% gagnent plus de
          1&nbsp;%.
        </li>
        <li>
          {losing === tenths.length && 'En moyenne, chaque dixième de la population perd, du plus modeste au plus aisé.'}
          {winning === tenths.length && 'En moyenne, chaque dixième de la population gagne.'}
          {losing < tenths.length &&
            winning < tenths.length &&
            `Dixièmes de la population qui perdent en moyenne : ${losing} sur ${tenths.length}. Qui gagnent : ${winning}.`}
          {top &&
            !hidden(top) &&
            ` Le ${groupLabel(top.id)} ${top.change_pct < 0 ? 'perd' : 'gagne'} en moyenne ${fmt(Math.abs(top.change_pct))}\u00a0%.`}
        </li>
        <li>
          {Number.isFinite(refStop) ? (
            <>
              <strong>La France «&nbsp;sans réforme&nbsp;» ne peut pas durer.</strong> Sa dette serait restructurée vers{' '}
              {refStop}. Les pertes que cela causerait ne sont pas comptées ici
              {year >= refStop && `, alors que ${year} vient après : la comparaison est fragile`}.
              Éviter cette crise demande de toute façon un effort&nbsp;:{' '}
              <a href="#sans-reforme">voir lequel</a>.
            </>
          ) : (
            'La France « sans réforme » ne connaît pas de restructuration de sa dette d’ici 2056 dans ce calcul.'
          )}
        </li>
        {typeof debt === 'number' && (
          <li>
            Avec ce paquet, la dette serait de {fmt(debt, 0)}&nbsp;% du PIB, si toutes les économies prévues sont faites
            et sans récession.
            {run.restructuring_year && ` Elle serait tout de même restructurée vers ${run.restructuring_year}.`} <a href="#et-si">Et si ce n&apos;est pas le cas&nbsp;?</a>
          </li>
        )}
      </ul>
    </div>
  )
}
