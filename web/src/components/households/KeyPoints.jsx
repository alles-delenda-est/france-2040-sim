// What a reader should not miss, said first: who loses, what is left, who pays, why, and how sure it is.

import { fmt } from '../../format.js'
import { eur, groupLabel, hidden, NO_REFORM, pct, THRESHOLDS, UNCERTAINTY, useDataFile } from './data.js'

const isNumber = (v) => typeof v === 'number'
/** « 93 % », « moins de 1 % » */
const share = (v) => `${v > 0 && v < 1 ? 'moins de 1' : fmt(v, 0)}\u00a0%`

export default function KeyPoints({ presetId, band, result, year, refStop, run, householdsM }) {
  const same = useDataFile(...NO_REFORM).data?.same_effort?.[presetId]
  const stabilised = useDataFile(...UNCERTAINTY).data?.packages?.[presetId]?.chances_pct?.debt_stabilised
  const rules = useDataFile(...THRESHOLDS).data?.rules
  const ifPay = rules?.pay?.years?.[year]
  const top = result.by_tenth.find((r) => r.id === 'top_0_1')
  const debt = run.path.find((r) => r.year === year)?.debt_pct_gdp
  const today = run.households?.['2026']?.median_ref
  const { effort } = result
  const officialFalls = result.poverty_pct - result.poverty_ref_pct <= -0.05
  // With the same effort alone: already rising in 2040, or falling and then rising again
  const later =
    same?.same_effort_debt_2051 > same?.same_effort_debt['2040']
      ? ', et la dette continue de monter'
      : same?.same_effort_rises_after_2040
        ? ', et la dette remonte ensuite'
        : ''
  const services = effort?.services_md > 0.5 && householdsM > 0 && (effort.services_md * 1000) / householdsM
  const change = (from) => pct(100 * (from / today - 1))
  return (
    <div className="panel-card hh-part hh-key-points">
      <h3>À retenir, en {year}</h3>
      <ul>
        <li>
          <strong>{share(result.lose_pct)} des habitants perdent</strong> plus de 1&nbsp;% de niveau de vie par rapport à
          la même année sans réforme ; {share(result.gain_pct)} gagnent.
          {top && !hidden(top) && ` Le ${groupLabel(top.id)} : ${pct(top.change_pct)}.`}{' '}
          <a href="#hh-cases">Trouver un ménage qui me ressemble</a>
        </li>
        <li>
          <strong>Au milieu de la population :</strong> {eur(result.median)} par an au lieu de {eur(result.median_ref)} (
          {pct(100 * (result.median / result.median_ref - 1))}).
          {isNumber(today) &&
            ` Par rapport à 2026, prix déduits : ${change(result.median)} avec ce paquet, ${change(result.median_ref)} sans réforme.`}
          {services && (
            <>
              {' '}
              <strong>
                Ce chiffre ne compte pas les {fmt(effort.services_md, 0)}&nbsp;Md€ par an retirés aux services publics, environ{' '}
                {eur(Math.round(services / 100) * 100)} par ménage.
              </strong>
            </>
          )}
          {isNumber(ifPay?.median_vs_2026_pct) &&
            year > 2026 &&
            ` Sans réforme, si les seuils des impôts et les aides suivaient les salaires au lieu des prix : ${pct(ifPay.median_vs_2026_pct)}${
              isNumber(rules.pay.debt_pct_gdp[year]) && isNumber(rules.law.debt_pct_gdp[year])
                ? `, avec une dette de ${fmt(rules.pay.debt_pct_gdp[year], 0)}\u00a0% du PIB au lieu de ${fmt(rules.law.debt_pct_gdp[year], 0)}\u00a0%`
                : ''
            }.`}
        </li>
        <li>
          {effort && (
            <>
              <strong>Qui paie :</strong> les ménages {fmt(effort.households_md, 0)}&nbsp;Md€ par an, les services publics{' '}
              {fmt(effort.services_md, 0)}&nbsp;Md€
              {effort.companies_md <= -0.5 && ` ; les entreprises reçoivent ${fmt(-effort.companies_md, 0)}\u00a0Md€`}.{' '}
            </>
          )}
          Pauvreté à seuil fixe : {fmt(result.poverty_fixed_pct)}&nbsp;% au lieu de {fmt(result.poverty_fixed_ref_pct)}
          &nbsp;%. Le taux officiel passe de {fmt(result.poverty_ref_pct)} à {fmt(result.poverty_pct)}&nbsp;%
          {officialFalls &&
            result.median < result.median_ref &&
            result.poverty_fixed_pct > result.poverty_fixed_ref_pct &&
            ', seulement parce que le niveau de vie médian baisse'}
          .
        </li>
        <li>
          <strong>Pourquoi un effort ?</strong>{' '}
          {Number.isFinite(refStop) ? (
            <>
              Sans réforme, l&apos;État ne pourrait plus rembourser toute sa dette vers {refStop}, d&apos;après ce modèle.
              Les pertes que cela causerait ne sont pas comptées ici
              {year >= refStop && ` : la comparaison est donc fragile pour ${year}`}.
            </>
          ) : (
            'Sans réforme, la dette monte sans arrêt.'
          )}
          {run.restructuring_year && ` Avec ce paquet, cela arriverait aussi, vers ${run.restructuring_year}.`}{' '}
          <a href="#sans-reforme">Ce paquet n&apos;est pas la seule solution</a>.
        </li>
        <li>
          <strong>Est-ce sûr ? Non.</strong>
          {isNumber(debt) && ` Dette : ${fmt(debt, 0)}\u00a0% du PIB si tout se passe comme prévu.`}
          {isNumber(stabilised) &&
            ` Sur 100 calculs avec récessions et imprévus, ${stabilised < 1 ? 'moins d’un stabilise' : `${fmt(stabilised, 0)} stabilisent`} la dette en 2056.`}
          {isNumber(same?.same_effort_debt['2040']) &&
            ` Sans les effets supposés sur la croissance, la dette serait${band === 'central' ? '' : ' (fourchette centrale)'} de ${fmt(same.same_effort_debt['2040'], 0)}\u00a0% au lieu de ${fmt(same.package_debt['2040'], 0)}\u00a0% en 2040${later}.`}{' '}
          <a href="#et-si">Voir les cas moins favorables</a>
        </li>
      </ul>
    </div>
  )
}
