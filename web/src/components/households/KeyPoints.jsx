// What a reader should not miss, said first: who loses, who gains, who pays, and what it is compared with.

import { fmt } from '../../format.js'
import { eur, groupLabel, hidden, NO_REFORM, pct, useDataFile } from './data.js'

const share = (v) => (v > 0 && v < 1 ? 'Moins de 1' : fmt(v, 0))
const isNumber = (v) => typeof v === 'number'

/** Debt with the same effort but no effect on growth, against the package, in points of GDP. */
const growthWorth = (same) =>
  ['2040', '2056']
    .filter((y) => isNumber(same?.package_debt[y]) && isNumber(same?.same_effort_debt[y]))
    .map((y) => ({ y, gap: Math.round(same.same_effort_debt[y]) - Math.round(same.package_debt[y]) }))

export default function KeyPoints({ presetId, result, year, refStop, run }) {
  const noReform = useDataFile(...NO_REFORM)
  const gaps = growthWorth(noReform.data?.same_effort?.[presetId])
  const tenths = result.by_tenth.filter((r) => /^D\d+$/.test(r.id) && !hidden(r))
  const losing = tenths.filter((r) => r.change_pct <= -0.05).length
  const winning = tenths.filter((r) => r.change_pct >= 0.05).length
  const top = result.by_tenth.find((r) => r.id === 'top_0_1')
  const debt = run.path.find((r) => r.year === year)?.debt_pct_gdp
  const { effort } = result
  const today = run.households?.['2026']?.median_ref
  return (
    <div className="panel-card hh-part hh-key-points">
      <h3>À retenir, en {year}</h3>
      <ul>
        <li>
          <strong>{share(result.lose_pct)}&nbsp;% des habitants perdent</strong> plus de 1&nbsp;% de niveau de vie par
          rapport à la même année sans réforme. {share(result.gain_pct)}&nbsp;% gagnent plus de 1&nbsp;%.
        </li>
        <li>
          <strong>Niveau de vie médian, après tous les impôts :</strong> {eur(result.median)} par an au lieu de{' '}
          {eur(result.median_ref)} ({pct(100 * (result.median / result.median_ref - 1))}).{' '}
          {losing === tenths.length && 'Chaque dixième de la population perd en moyenne.'}
          {winning === tenths.length && 'Chaque dixième de la population gagne en moyenne.'}
          {losing < tenths.length &&
            winning < tenths.length &&
            `Dixièmes qui perdent en moyenne : ${losing} sur ${tenths.length} ; qui gagnent : ${winning}.`}
          {top &&
            !hidden(top) &&
            ` Le ${groupLabel(top.id)} ${top.change_pct < 0 ? 'perd' : 'gagne'} ${fmt(Math.abs(top.change_pct))}\u00a0%.`}
        </li>
        {isNumber(today) && year > 2026 && (
          <li>
            <strong>Par rapport à 2026,</strong> ce niveau de vie médian change de {pct(100 * (result.median / today - 1))} avec
            ce paquet, et de {pct(100 * (result.median_ref / today - 1))} sans réforme, inflation déduite.
          </li>
        )}
        <li>
          <strong>Pauvreté, taux officiel :</strong> {fmt(result.poverty_ref_pct)}&nbsp;% sans réforme,{' '}
          {fmt(result.poverty_pct)}&nbsp;% avec ; le seuil bouge avec le niveau de vie médian.
        </li>
        {isNumber(result.poverty_fixed_ref_pct) && (
          <li>
            <strong>Pauvreté à seuil fixe, après tous les impôts :</strong> {fmt(result.poverty_fixed_ref_pct)}&nbsp;% sans
            réforme, {fmt(result.poverty_fixed_pct)}&nbsp;% avec.
          </li>
        )}
        {effort && (
          <li>
            <strong>Qui supporte l&apos;effort :</strong> les ménages {fmt(effort.households_md, 0)}&nbsp;Md€ par an, les
            services publics {fmt(effort.services_md, 0)}&nbsp;Md€.
            {effort.companies_md <= -0.5 && ` Les entreprises reçoivent ${fmt(-effort.companies_md, 0)}\u00a0Md€.`}
          </li>
        )}
        <li>
          {Number.isFinite(refStop) ? (
            <>
              <strong>La France «&nbsp;sans réforme&nbsp;» ne peut pas durer :</strong> sa dette serait restructurée vers{' '}
              {refStop}. Ces pertes-là ne sont pas comptées
              {year >= refStop && `, alors que ${year} vient après : la comparaison est fragile`}.{' '}
              <a href="#sans-reforme">Un effort est nécessaire de toute façon</a>.
            </>
          ) : (
            'La France « sans réforme » ne connaît pas de restructuration de sa dette d’ici 2056 dans ce calcul.'
          )}
        </li>
        {isNumber(debt) && (
          <li>
            <strong>Dette avec ce paquet : {fmt(debt, 0)}&nbsp;% du PIB</strong>, si toutes les économies prévues sont
            faites et sans récession.
            {run.restructuring_year && ` Elle serait tout de même restructurée vers ${run.restructuring_year}.`}{' '}
            <a href="#et-si">Et si ce n&apos;est pas le cas&nbsp;?</a>
          </li>
        )}
        {gaps.length > 0 && (
          <li>
            <strong>La comparaison la plus juste :</strong> le même effort, sans aucun effet sur la croissance, laisserait
            une dette{' '}
            {gaps
              .map(({ y, gap }) =>
                gap === 0
                  ? `égale en ${y}`
                  : `plus ${gap > 0 ? 'haute' : 'basse'} de ${Math.abs(gap)} point${Math.abs(gap) > 1 ? 's' : ''} de PIB en ${y}`,
              )
              .join(' et ')}{' '}
            (fourchette centrale). L&apos;écart vient seulement des effets supposés sur la croissance.
          </li>
        )}
      </ul>
    </div>
  )
}
