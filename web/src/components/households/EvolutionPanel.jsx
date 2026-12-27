// 3. The country over time, with the new calculation (households included) against the older one.

import { fmt } from '../../format.js'
import DataTable from './DataTable.jsx'
import LineChart from './LineChart.jsx'
import { COLORS, lastValidYear, pathPoints } from './data.js'

const CHARTS = [
  {
    field: 'gdp_vs_ref_pct',
    title: 'PIB (richesse produite)',
    subtitle: 'Écart avec l’absence de réforme, en %',
    unit: '%',
    signed: true,
    minSpan: 1,
  },
  {
    field: 'jobs_vs_ref_k',
    title: 'Emplois',
    subtitle: 'Écart avec l’absence de réforme, en milliers',
    unit: 'milliers',
    digits: 0,
    signed: true,
    minSpan: 100,
  },
  {
    field: 'real_wage_vs_ref_pct',
    title: 'Salaires, hausse des prix déduite',
    subtitle: 'Écart avec l’absence de réforme, en %',
    unit: '%',
    signed: true,
    minSpan: 1,
  },
  {
    field: 'balance_pct_gdp',
    title: 'Solde public (déficit ou excédent)',
    subtitle: 'Recettes moins dépenses, en % du PIB. Sous zéro : déficit',
    unit: '%',
    signed: true,
    level: true,
  },
  {
    field: 'debt_pct_gdp',
    title: 'Dette publique',
    subtitle: 'En % du PIB',
    unit: '%',
    digits: 0,
    level: true,
  },
]

/** Prudent-to-ambitious span of one field, for the years where every band may be drawn. */
function spanOf(scenario, field) {
  const runs = Object.values(scenario.bands).map((r) => new Map(pathPoints(r.path, field, lastValidYear(r)).map((p) => [p.x, p.y])))
  if (runs.length < 2) return []
  return [...runs[0].keys()]
    .filter((x) => runs.every((m) => m.has(x)))
    .map((x) => {
      const values = runs.map((m) => m.get(x))
      return { x, low: Math.min(...values), high: Math.max(...values) }
    })
}

export default function EvolutionPanel({ scenario, run, reference, year, isReference, households }) {
  const last = lastValidYear(run)
  const stopOf = (r) => (Number.isFinite(lastValidYear(r)) ? lastValidYear(r) + 1 : null)
  const older = run.path_without_households ?? []
  const olderStop = older.find((r) => r.valid === false)?.year ?? null
  const [now, then] = [run.path, older].map((rows) => rows?.find((r) => r.year === year && r.valid !== false))

  const charts = CHARTS.filter((c) => c.level || !isReference).map((c) => {
    const span = isReference ? [] : spanOf(scenario, c.field)
    return {
      ...c,
      zero: !c.level,
      areas: span.some((p) => p.high - p.low > 1e-9)
        ? [{ label: 'Prudente à ambitieuse', color: COLORS.reform, points: span }]
        : [],
      series: [
        ...(isReference
          ? []
          : [
              {
                id: 'reform',
                label: 'Nouveau calcul',
                color: COLORS.reform,
                points: pathPoints(run.path, c.field, last),
                stopYear: stopOf(run),
              },
              {
                id: 'older',
                label: 'Ancien calcul',
                color: COLORS.older,
                dash: '7 4',
                points: pathPoints(older, c.field),
                stopYear: olderStop,
              },
            ]),
        ...(c.level
          ? [
              {
                id: 'reference',
                label: 'Sans réforme',
                color: COLORS.reference,
                dash: '3 3',
                points: pathPoints(reference?.path, c.field, lastValidYear(reference)),
                stopYear: stopOf(reference),
              },
            ]
          : []),
      ],
    }
  })

  return (
    <>
      <p>
        Le nouveau calcul suit {fmt(households, 0)} ménages simulés : leurs impôts, leurs aides et leurs revenus
        changent chaque année et reviennent dans les comptes publics. L&apos;ancien calcul gardait le
        rendement de chaque impôt à une part fixe du PIB et partageait la croissance également entre tous.
        {!isReference && now && then && (
          <>
            {' '}
            En {year}, la dette est de <strong>{fmt(now.debt_pct_gdp, 0)}&nbsp;% du PIB</strong> avec le nouveau
            calcul et de <strong>{fmt(then.debt_pct_gdp, 0)}&nbsp;%</strong> avec l&apos;ancien.
            {Math.abs(now.debt_pct_gdp - then.debt_pct_gdp) < 3 &&
              ' Les deux courbes se touchent presque : compter les ménages change peu la dette.'}
          </>
        )}
      </p>
      {Number.isFinite(last) && (
        <p className="hh-warning">
          <strong>{isReference ? 'Sans réforme' : 'Avec ce paquet'}, la dette est restructurée vers {last + 1}.</strong>{' '}
          Les prêteurs s&apos;arrêtent et l&apos;État ne rembourse plus tout. Le modèle ne sait pas décrire la suite :
          les courbes s&apos;arrêtent là.
        </p>
      )}
      <div className="hh-chart-grid">
        {charts.map(({ field, ...c }) => (
          <LineChart key={field} {...c} year={year} />
        ))}
      </div>
      {!isReference && (
        <>
          <p className="muted-note">
            « Nouveau calcul » et « Ancien calcul » : tous deux avec le paquet choisi. L&apos;ancien ne donnait ni les
            emplois ni les salaires. Dans les trois premiers graphiques, zéro veut dire « comme sans réforme ». Un
            écart de PIB de +1 % ne veut pas dire 1 % de croissance en plus chaque année, mais un pays 1 % plus riche
            cette année-là.
          </p>
          <DataTable
            summary="Voir les impôts des ménages, année par année"
            caption="Impôts payés par les ménages, écart avec l'absence de réforme (milliards d'euros de 2026)"
            rows={pathPoints(run.path, 'household_taxes_vs_ref_md', last)}
            columns={[
              { label: 'Année', value: (p) => p.x },
              { label: 'Écart, Md€', value: (p) => fmt(p.y, 1) },
            ]}
          />
        </>
      )}
      {run.loop && !run.loop.converged && (
        <p className="hh-warning">
          Le calcul fait plusieurs allers-retours entre les ménages et les comptes publics. Ici, il ne s&apos;est pas
          stabilisé (dernier changement : {fmt(run.loop.largest_change_pct, 2)} %). Lisez ces chiffres avec prudence.
        </p>
      )}
    </>
  )
}
