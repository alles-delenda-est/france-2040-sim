// « Et si tout ne se passe pas comme prévu ? »: the study of docs/UNCERTAINTY.md, computed in advance.
// Figures: web/public/data/uncertainty.json, written by `python -m france_2040.web_tables`.

import { fmt } from '../../format.js'
import DocLink from '../DocLink.jsx'
import DataTable, { PlainTable } from './DataTable.jsx'
import DataSection, { Message, PackageSelect, Part } from './Frame.jsx'
import LineChart from './LineChart.jsx'
import { COLORS, UNCERTAINTY, useDataFile } from './data.js'

const YEAR = 2040
const LIMIT = 250 // % of GDP: beyond, lenders stop (docs/RISK_PREMIUM.md)

const chance = (v) => {
  if (typeof v !== 'number') return '–'
  if (v < 1) return 'moins de 1\u00a0%'
  if (v > 99) return 'plus de 99\u00a0%'
  return `${fmt(v, 0)}\u00a0%`
}
const debt = (v) => (typeof v === 'number' ? `${fmt(v, 0)}\u00a0%` : 'restructurée')
const isNumber = (v) => typeof v === 'number'

function DebtFan({ study, result, isReference }) {
  const { years } = study
  const points = (pick) =>
    years.map((x, i) => ({ x, y: pick(i) })).filter((p) => isNumber(p.y))
  const span = (low, high) => ({
    color: COLORS.reform,
    // No figure = the debt has been restructured in that share of the draws: shown at the limit
    points: years.map((x, i) => {
      const [a, b] = [result.debt_percentiles[i][low], result.debt_percentiles[i][high]]
      return { x, low: Math.min(a ?? LIMIT, LIMIT), high: Math.min(b ?? LIMIT, LIMIT), texts: [a, b] }
    }),
    format: ({ texts }) => {
      const [a, b] = texts
      if (!isNumber(a)) return 'restructurée'
      return isNumber(b) ? `${fmt(a, 0)} à ${debt(b)}` : `${debt(a)} à restructuration`
    },
  })
  const stopOf = (list) => {
    const i = list.findIndex((v) => !isNumber(v))
    return i < 0 ? null : years[i]
  }
  const medians = result.debt_percentiles.map((p) => p[2])
  return (
    <LineChart
      title="Dette publique"
      subtitle="En % du PIB"
      unit="%"
      digits={0}
      year={YEAR}
      top={LIMIT}
      limit={{ y: LIMIT, label: `${LIMIT} % : les prêteurs s'arrêtent` }}
      areas={[
        { ...span(0, 4), label: '9 calculs sur 10' },
        { ...span(1, 3), label: '1 calcul sur 2' },
      ]}
      series={[
        {
          id: 'median',
          label: 'Calcul du milieu',
          color: COLORS.reform,
          points: points((i) => medians[i]),
          stopYear: stopOf(medians),
        },
        {
          id: 'central',
          label: isReference ? 'Calcul central, sans récession' : 'Calcul central : tout se passe comme prévu',
          color: COLORS.older,
          dash: '7 4',
          points: points((i) => result.central_run_debt[i]),
          stopYear: stopOf(result.central_run_debt),
        },
      ]}
      note="« Calcul du milieu » : la moitié des calculs finit au-dessus, l'autre moitié en dessous. Quand une zone touche le haut, la dette a été restructurée dans une partie des calculs."
    />
  )
}

function Chances({ study, result, reference, isReference }) {
  return (
    <ul className="hh-chances">
      {study.goals.map((g) => {
        const value = result.chances_pct[g.id]
        return (
          <li key={g.id}>
            <span>{g.label}</span>
            <strong>{chance(value)}</strong>
            <span className="hh-chance-bar" aria-hidden="true">
              <span style={{ width: `${value}%`, background: isReference ? COLORS.reference : COLORS.reform }} />
            </span>
            {!isReference && <small className="muted-note">Sans réforme : {chance(reference.chances_pct[g.id])}</small>}
          </li>
        )
      })}
    </ul>
  )
}

/** Chance of a stabilised debt by date: it can pass the test, then fail it as costs rise. */
function ByDate({ result, label }) {
  const dates = Object.keys(result.stabilised_in_pct)
  const [first, last] = [dates[0], dates.at(-1)].map((y) => result.stabilised_in_pct[y])
  return (
    <>
      {first >= 10 && first >= 1.5 * last && (
        <p className="hh-lead">
          <strong>Quand ce paquet stabilise la dette, la hausse des coûts défait souvent le résultat ensuite.</strong> Le
          critère est rempli dans {chance(first)} des calculs en {dates[0]}, mais dans {chance(last)} en {dates.at(-1)}.
        </p>
      )}
      <PlainTable
        caption={`${label} : part des calculs, selon la date`}
        rows={[
          { label: 'Dette stabilisée ou en baisse', values: result.stabilised_in_pct },
          { label: 'Dette plus basse qu\'en 2026', values: result.debt_below_2026_in_pct },
        ]}
        columns={[
          { label: 'Critère', value: (r) => r.label },
          ...dates.map((y) => ({ label: y, value: (r) => chance(r.values[y]) })),
        ]}
      />
      <p className="muted-note">
        Dette stabilisée : déficit de 3&nbsp;% du PIB au plus cette année-là, et dette pas plus haute que cinq ans plus
        tôt (à un demi-point près). Sans nouvelle mesure, de 2028 à 2056, les comptes publics perdent 2,6 points de PIB
        avant intérêts : santé et dépendance (0,9), autres dépenses (0,8), taxes sur les carburants et le gaz qui
        s&apos;effacent (0,5), retraites (0,4). Un paquet voté une seule fois ne suit pas cette
        pente ; seul l&apos;âge de la retraite s&apos;adapte, avec l&apos;espérance de vie.
      </p>
    </>
  )
}

const causes = (list) => list.map((c) => `${c.label} (${fmt(c.share_pct, 0)}\u00a0%)`).join(', ')

function Results({ study, scenarios, presetId, onPreset, isReference }) {
  const result = study.packages[presetId]
  if (!result) return <Message>L&apos;étude n&apos;a pas encore été faite pour ce paquet.</Message>
  const reference = study.packages.statu_quo
  const i = study.years.indexOf(YEAR)
  const [median, central] = [result.debt_percentiles[i][2], result.central_run_debt[i]]
  const [low, middle, high] = study.savings_share_pct
  const label = scenarios.find((s) => s.id === presetId)?.label
  return (
    <>
      <p>
        Ailleurs, sauf dans ses scénarios très pessimistes, l&apos;Atlas suppose que{' '}
        <strong>100&nbsp;% des économies prévues sont faites</strong> et qu&apos;il n&apos;y a{' '}
        <strong>aucune récession</strong> d&apos;ici 2056. C&apos;est le « calcul central ». Ici, le même modèle tourne {fmt(study.draws, 0)} fois. À chaque
        fois, les récessions, les taux d&apos;intérêt, la croissance, l&apos;effet des réformes et la part des économies
        vraiment faites changent ({middle}&nbsp;% au milieu, le plus souvent entre {low} et {high}&nbsp;%).
      </p>
      <p className="hh-warning">
        <strong>Ce ne sont pas les chances réelles de réussite.</strong> Les pourcentages disent combien de fois
        l&apos;objectif est atteint si ce modèle est juste. La vraie incertitude est plus grande. Tout est calculé à
        l&apos;avance, avec les mêmes hasards : rien ici ne suit la fourchette ni les autres réglages de la page.
      </p>
      <div className="hh-controls is-static">
        <PackageSelect scenarios={scenarios} value={presetId} onChange={onPreset} />
      </div>

      <Part id="et-si-dette" title={`La dette : ${label}`}>
        <p className="hh-lead">
          En {YEAR}, la dette du calcul du milieu est de <strong>{debt(median)} du PIB</strong>, contre{' '}
          <strong>{debt(central)}</strong> dans le calcul central. Seuls {fmt(result.draws_below_central_2040_pct, 0)}&nbsp;%
          des calculs donnent moins de dette que le calcul central.
        </p>
        <p className="muted-note">
          Les impôts rendus par les ménages sont ceux du calcul central dans tous les calculs : ils ne varient pas avec
          les imprévus.
        </p>
        <DebtFan study={study} result={result} isReference={isReference} />
        <p>
          <strong>Ce qui fait le plus varier la dette de 2040 :</strong> {causes(result.causes.debt_2040)}.{' '}
          <strong>Celle de 2056 :</strong> {causes(result.causes.debt_2056)}.
        </p>
        <p className="muted-note">
          <strong>Jusqu&apos;en 2030, la zone est sans doute trop étroite.</strong> Sans réforme, l&apos;écart entre bons et
          mauvais cas (les 10&nbsp;% extrêmes mis à part de chaque côté) y est de {fmt(study.width_2030, 0)} points de
          PIB en 2030. À cinq ans environ, la Commission européenne trouve 18 points, la Banque de France 25 à 29 et,
          selon elle, la Banque centrale européenne 38.
        </p>
        {result.low_to_high.length > 0 && (
          <DataTable
            summary="Qu'est-ce qui change le plus les chances de stabiliser la dette ?"
            caption={`${label} : dette stabilisée en 2056, si une hypothèse prend sa valeur basse, puis haute`}
            rows={result.low_to_high}
            columns={[
              { label: 'Hypothèse', value: (r) => r.label.charAt(0).toUpperCase() + r.label.slice(1) },
              { label: 'Valeur basse', value: (r) => chance(r.p10_pct) },
              { label: 'Valeur haute', value: (r) => chance(r.p90_pct) },
            ]}
          />
        )}
        {result.if.length > 0 && (
          <DataTable
            summary="Et si on change une seule hypothèse ?"
            caption={`${label} : effet d'une seule hypothèse, les autres étant tirées au sort`}
            rows={[
              {
                label: 'Résultat de base',
                stabilised_pct: result.chances_pct.debt_stabilised,
                no_restructuring_pct: result.chances_pct.no_restructuring,
                median_debt_2040: median,
              },
              ...result.if,
            ]}
            columns={[
              { label: 'Hypothèse', value: (r) => r.label },
              { label: 'Dette stabilisée en 2056', value: (r) => chance(r.stabilised_pct) },
              { label: 'Pas de restructuration', value: (r) => chance(r.no_restructuring_pct) },
              { label: 'Dette de 2040, calcul du milieu', value: (r) => debt(r.median_debt_2040) },
            ]}
          />
        )}
      </Part>

      <Part id="et-si-date" title="Dette stabilisée : jusqu'à quand ?">
        <ByDate result={result} label={label} />
      </Part>

      <Part folded id="et-si-buts" title="Combien de calculs atteignent chaque objectif ?">
        <Chances study={study} result={result} reference={reference} isReference={isReference} />
        <p className="muted-note">
          Dette stabilisée : déficit de 3&nbsp;% du PIB au plus en 2056, et dette pas plus haute qu&apos;en 2051 (à un
          demi-point près). PIB plus haut que sans réforme : presque sûr par construction, car les études retenues ne
          donnent jamais d&apos;effet contraire à celui attendu. Le niveau de vie et la pauvreté ne sont pas dans cette
          étude.
        </p>
        <DataTable
          summary="Comparer tous les paquets"
          caption="Part des calculs qui atteignent l'objectif"
          rows={study.goals}
          columns={[
            { label: 'Objectif', value: (g) => g.label },
            ...scenarios
              .filter((s) => study.packages[s.id])
              .map((s) => ({ label: s.label, value: (g) => chance(study.packages[s.id].chances_pct[g.id]) })),
          ]}
        />
      </Part>

      <Part id="et-si-limites" title="Ce que cette étude laisse de côté">
        <p>
          Un choix pèse sur le résultat : dans cette étude, <strong>une récession coûte plus aux comptes publics que les
          bonnes années ne leur rapportent</strong>, car les dépenses d&apos;urgence ne sont jamais récupérées. C&apos;est ce qui
          s&apos;est passé en 2009 et en 2020, mais deux cas sont peu.
        </p>
        <ul className="hh-limits">
          <li>Les erreurs du modèle lui-même : ses équations sont les mêmes à chaque fois.</li>
          <li>Ce que personne n&apos;a prévu : guerre, crise bancaire, crise de l&apos;euro, choc climatique plus rapide.</li>
          <li>
            La politique : chaque paquet est voté en entier en 2027 et jamais défait. Sans réforme, personne ne réagit,
            même quand la dette s&apos;envole.
          </li>
          <li>Les réformes qui auraient l&apos;effet inverse de celui attendu.</li>
          <li>La croissance perdue à long terme si l&apos;on dépense moins pour la santé, l&apos;école ou la recherche.</li>
          <li>Les erreurs de chiffrage de chaque mesure.</li>
          <li>Les mauvaises nouvelles qui arrivent ensemble : ici, une récession ne fait pas monter les taux.</li>
        </ul>
        <p>
          En tenir compte ferait surtout baisser les chances, ou élargirait l&apos;écart entre bons et mauvais cas.{' '}
          <DocLink file="UNCERTAINTY.md">L&apos;étude complète (en anglais)</DocLink>
        </p>
      </Part>
    </>
  )
}

export default function WhatIfSection(props) {
  return (
    <DataSection
      id="et-si"
      title="Et si tout ne se passe pas comme prévu ?"
      file={useDataFile(...UNCERTAINTY)}
      choice={props.presetId}
    >
      {(study) => <Results study={study} isReference={props.presetId === 'statu_quo'} {...props} />}
    </DataSection>
  )
}
