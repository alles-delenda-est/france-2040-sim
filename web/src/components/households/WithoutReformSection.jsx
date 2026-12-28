// « Et sans réforme ? »: the orderly effort that avoids a debt crisis, beside the packages, and in a
// closed fold what a crisis could cost (docs/CRISIS_COST.md: three cases together, never one alone).
// Figures: web/public/data/no_reform.json, written by `python -m france_2040.web_tables`.

import { fmt } from '../../format.js'
import DocLink from '../DocLink.jsx'
import { PlainTable } from './DataTable.jsx'
import DataSection, { Part } from './Frame.jsx'
import SlidingBox from './SlidingBox.jsx'
import { COLORS, DYNAMIC, eur, eurChange, NO_REFORM, pct, useDataFile } from './data.js'

const debtLevel = (v) => (typeof v === 'number' ? `${fmt(v, 0)}\u00a0%` : 'restructurée')
const points = (v) => `${fmt(v)} point${v >= 2 ? 's' : ''}`

function EffortRow({ label, value, most, color, chosen, children }) {
  return (
    <li className={chosen ? 'is-chosen' : ''}>
      <span>{label}</span>
      <strong>{points(value)}</strong>
      <span className="hh-chance-bar" aria-hidden="true">
        <span style={{ width: `${(100 * Math.max(value, 0)) / most}%`, background: color }} />
      </span>
      <small className="muted-note">{children}</small>
    </li>
  )
}

const KINDS = [
  { id: 'mild', label: 'Légère', text: 'accord rapide avec les prêteurs, aide des partenaires et de la BCE' },
  { id: 'middle', label: 'Moyenne', text: 'comme en Espagne, au Portugal, en Italie et à Chypre après 2010' },
  { id: 'severe', label: 'Grave', text: 'tardive et désordonnée, à mi-chemin entre ces pays et la Grèce' },
]
const SERIES = [
  { id: 'gdp', label: 'PIB' },
  { id: 'jobs', label: 'Emplois' },
  { id: 'real_wage', label: 'Salaires, prix déduits' },
  { id: 'pension', label: 'Pension moyenne, prix déduits' },
]

function CrisisFold({ data }) {
  const cell = ([low, central, high]) => (
    <>
      <strong>{pct(central, 0)}</strong>
      <small className="hh-level">
        {fmt(low, 0)} à {pct(high, 0)}
      </small>
    </>
  )
  return (
    <details className="hh-details panel-card">
      <summary>Que coûterait une crise de la dette ? Trois cas, très incertains</summary>
      <div className="hh-part">
        <p>
          Personne n&apos;a vu un grand pays riche de la zone euro restructurer une dette de 250&nbsp;% du PIB. Ces
          chiffres viennent d&apos;autres pays et d&apos;autres époques : ils donnent un ordre de grandeur, pas une
          prévision. <strong>Lisez les trois cas ensemble.</strong> Aucun autre chiffre de l&apos;Atlas ne les utilise.
        </p>
        <SlidingBox label="Trois cas de crise">
          <table className="hh-bars hh-crisis">
            <caption>
              Écart avec la même année sans crise, en gros la valeur centrale, en petit la fourchette
            </caption>
            <thead>
              <tr>
                <th scope="col">Crise</th>
                {KINDS.map((k) => (
                  <th key={k.id} scope="col">
                    {k.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {['3', '10'].flatMap((after) =>
                SERIES.map((s) => (
                  <tr key={s.id + after} className={s.id === 'gdp' && after === '10' ? 'is-separate' : ''}>
                    <th scope="row">
                      {s.label}
                      <small className="hh-level">{after} ans après</small>
                    </th>
                    {KINDS.map((k) => (
                      <td key={k.id}>{cell(data.crisis[k.id][s.id][after])}</td>
                    ))}
                  </tr>
                )),
              )}
            </tbody>
          </table>
        </SlidingBox>
        <ul className="hh-limits">
          {KINDS.map((k) => (
            <li key={k.id}>
              <strong>{k.label} :</strong> {k.text}.
            </li>
          ))}
          <li>
            Au milieu, le PIB est plus bas de 3 à 10&nbsp;% trois ans après, selon le pays. Le cas grave repose sur un seul
            pays, la Grèce, et sur une règle que nous avons choisie : la moitié du chemin.
          </li>
          <li>
            Ce sont des écarts observés avec la France, pas une preuve de cause. Ces pays sortaient aussi de bulles du
            crédit : le coût pour la France est peut-être surestimé.
          </li>
          <li>
            Dans l&apos;autre sens, la dette française serait bien plus lourde que la leur, et le pays trop grand pour être
            secouru de la même façon.
          </li>
          <li>
            Pensions : hors de Grèce, la pension moyenne n&apos;a pas baissé par rapport à la France. C&apos;est sans doute trop
            optimiste : les nouveaux retraités, mieux payés, cachent les baisses des autres.
          </li>
          <li>Pertes d&apos;épargne, baisse des prix des logements, départs à l&apos;étranger et santé ne sont pas comptés.</li>
          <li>Une crise n&apos;évite pas l&apos;effort : il faudrait encore le faire ensuite, d&apos;un coup.</li>
        </ul>
        <p>
          <DocLink file="CRISIS_COST.md">Sources et méthode (en anglais)</DocLink>
        </p>
      </div>
    </details>
  )
}

function Results({ data, dynamic, scenarios, presetId }) {
  const year = data.compared_in
  const [first, ...later] = data.efforts
  const packages = scenarios
    .filter((s) => typeof data.packages_pct_gdp[s.id] === 'number')
    .map((s) => ({
      ...s,
      effort: data.packages_pct_gdp[s.id],
      result: dynamic?.scenarios?.[s.id]?.bands?.central?.households?.[year],
      stop: dynamic?.scenarios?.[s.id]?.bands?.central?.restructuring_year,
    }))
  const shown = packages.map((p) => ({ ...p, ...data.same_effort[p.id] })).find((p) => p.id === presetId)
  const most = Math.max(...data.efforts.map((e) => e.pct_gdp), ...packages.map((p) => p.effort))
  return (
    <>
      <p>
        Sans réforme, la dette monte sans arrêt. Dans ce modèle, elle serait restructurée vers{' '}
        <strong>{data.restructuring_year}</strong>, ou vers {data.restructuring_year_if_panic} si les marchés paniquent.
        Cette France-là n&apos;est donc pas un choix possible sur trente ans. <strong>Mais les paquets de
        l&apos;Atlas ne sont pas la seule autre voie.</strong>
      </p>
      <Part id="sans-reforme-effort" title="Quel effort suffirait à stabiliser la dette ?">
        <p className="hh-lead">
          Il faudrait améliorer durablement les comptes publics de <strong>{points(first.pct_gdp)} de PIB</strong>, en{' '}
          {data.phase_in_years} ans à partir de {first.start}. Cela fait {fmt(first.md, 0)}&nbsp;milliards d&apos;euros par
          an, soit environ <strong>{eur(first.eur_per_household)} par an et par ménage</strong> en moyenne, si les
          ménages payaient tout. Plus on attend, plus l&apos;effort est grand.
        </p>
        <h4>Effort nécessaire pour que la dette soit stabilisée en 2056</h4>
        <ul className="hh-chances">
          {[first, ...later].map((e) => (
            <EffortRow
              key={e.start}
              label={`Effort ordonné, dès ${e.start}`}
              value={e.pct_gdp}
              most={most}
              color={COLORS.reference}
            >
              Environ {eur(e.eur_per_household)} par an et par ménage, si les ménages payaient tout. Dette au plus haut :{' '}
              {debtLevel(e.peak_debt_pct_gdp)} du PIB. En 2040 : {debtLevel(e.debt_2040)}. En 2056 : {debtLevel(e.debt_2056)}.
            </EffortRow>
          ))}
        </ul>
        <p className="muted-note">
          Le critère est le même que pour les paquets : déficit de 3&nbsp;% du PIB au plus en 2056, et dette pas plus haute
          qu&apos;en 2051 (à un demi-point près). Si les dépenses d&apos;éducation baissaient avec le nombre d&apos;élèves, comme le
          prévoit la Commission européenne, l&apos;effort dès {first.start} serait de {points(first.if_education_falls_pct_gdp)}.
        </p>
        <h4>Ce que font les paquets, en {year}</h4>
        <ul className="hh-chances">
          {packages.map((p) => (
            <EffortRow
              key={p.id}
              label={p.label}
              value={p.effort}
              most={most}
              color={COLORS.reform}
              chosen={p.id === presetId}
            >
              {typeof p.result?.mean_change_household_eur === 'number'
                ? `Revenu des ménages : ${eurChange(p.result.mean_change_household_eur)} par an et par ménage en moyenne.`
                : 'Effet sur le revenu des ménages : pas encore calculé.'}
              {p.result?.effort?.services_md >= 0.5 &&
                ` En plus, ${fmt(p.result.effort.services_md, 0)} Md€ de moins pour les services publics.`}
              {p.stop && ` La dette serait tout de même restructurée vers ${p.stop}.`}
            </EffortRow>
          ))}
        </ul>
        <PlainTable
          caption="Dette en % du PIB : chaque paquet, et le même effort sans aucun effet sur la croissance"
          rows={packages.filter((p) => data.same_effort[p.id]).map((p) => ({ ...p, ...data.same_effort[p.id] }))}
          columns={[
            { label: 'Paquet', value: (p) => p.label },
            { label: 'Effort propre, points de PIB', value: (p) => fmt(p.effort_2040_pct_gdp) },
            ...['2040', '2056'].flatMap((y) => [
              { label: `Dette ${y}, paquet`, value: (p) => debtLevel(p.package_debt[y]) },
              { label: `Dette ${y}, même effort seul`, value: (p) => debtLevel(p.same_effort_debt[y]) },
            ]),
          ]}
        />
        <p>
          <strong>C&apos;est la comparaison la plus juste.</strong> « Même effort seul » : les mêmes montants, les mêmes
          années, mais sans effet durable sur la croissance, ni bon ni mauvais. L&apos;écart entre les deux colonnes est ce que
          valent les effets des réformes sur la croissance dans ce modèle. Si ces effets n&apos;arrivent pas,
          l&apos;écart disparaît.
        </p>
        {shown?.package_stabilised && !shown.same_effort_stabilised && (
          <p>
            Sans ces effets, la dette de « {shown.label} » n&apos;est plus stabilisée
            {shown.same_effort_debt_2051 < shown.same_effort_debt['2056'] &&
              (shown.same_effort_debt_2051 < shown.same_effort_debt['2040']
                ? ' : elle remonte après 2051'
                : ' : elle ne cesse de monter')}{' '}
            et le déficit atteint{' '}
            {fmt(shown.same_effort_deficit_2056)}&nbsp;% du PIB en 2056.
          </p>
        )}
        <p className="muted-note">
          Points de PIB : gain sur le solde public avant intérêts. Pour les paquets, il vient du calcul central (économies
          faites en entier, aucune récession) et compte aussi les recettes tirées de la croissance. L&apos;« effort propre » du tableau ne les compte pas.
        </p>
        {shown && (
          <p>
            Compté de la même façon que l&apos;effort ordonné, l&apos;effort propre du paquet ferait environ{' '}
            <strong>{eur(shown.effort_eur_per_household)} par an et par ménage</strong>.
          </p>
        )}
        <p className="hh-note">
          <strong>Pour comparer les euros.</strong> Tous sont par an et par ménage. Mais l&apos;effort ordonné fait tout
          payer aux ménages, sans compter d&apos;effet durable sur l&apos;emploi ou les salaires. Le chiffre des paquets compte
          les emplois et les salaires en plus, et laisse à part les services publics réduits. Il est aussi au niveau de
          revenu de {year}, l&apos;autre à celui de 2026.
        </p>
        <ul className="hh-limits">
          <li>L&apos;effort ordonné ne dit pas quels impôts monter ni quelles dépenses baisser : c&apos;est un choix politique.</li>
          <li>
            Il pèserait un moment sur l&apos;activité : de {fmt(Math.abs(first.worst_gdp_pct[0]))} à{' '}
            {fmt(Math.abs(first.worst_gdp_pct[1]))}&nbsp;% de PIB en moins la pire année, pour un départ en {first.start}.
            Le frein durable des hausses d&apos;impôt n&apos;est pas compté, ce qui avantage cette voie.
          </li>
          <li>Lui aussi suppose qu&apos;il n&apos;y a pas de récession.</li>
        </ul>
      </Part>
      <CrisisFold data={data} />
    </>
  )
}

export default function WithoutReformSection(props) {
  const dynamic = useDataFile(...DYNAMIC)
  return (
    <DataSection id="sans-reforme" title="Et sans réforme ?" file={useDataFile(...NO_REFORM)} choice={props.presetId}>
      {(data) => <Results data={data} dynamic={dynamic.data} {...props} />}
    </DataSection>
  )
}
