// 4. Who gains and who loses; inequality and poverty.

import { fmt } from '../../format.js'
import ChangeBars from './ChangeBars.jsx'
import DataTable from './DataTable.jsx'
import LineChart from './LineChart.jsx'
import { bandRange, changeExtent, COLORS, householdPoints, lastValidYear } from './data.js'

const SHARES = [
  { id: 'gain_pct', label: 'Gagnent plus de 1 %', color: COLORS.gain, ink: '#04211e' },
  { id: 'same_pct', label: 'Changent de moins de 1 %', color: COLORS.same, ink: '#ffffff' },
  { id: 'lose_pct', label: 'Perdent plus de 1 %', color: COLORS.loss, ink: '#1f0d04' },
]

// Below this share (%), the figure does not fit in the bar on a phone: it goes in the legend
const LABEL_MIN = 14

function ShareBar({ result }) {
  return (
    <div>
      <div className="hh-shares" aria-hidden="true">
        {SHARES.filter((s) => result[s.id] > 0).map((s) => (
          <span key={s.id} style={{ flexGrow: result[s.id], background: s.color, color: s.ink }}>
            {result[s.id] >= LABEL_MIN && `${fmt(result[s.id], 0)} %`}
          </span>
        ))}
      </div>
      <ul className="hh-share-legend">
        {SHARES.map((s) => (
          <li key={s.id}>
            <span className="hh-square" style={{ background: s.color }} aria-hidden="true" />
            <span>{s.label}</span>
            <strong className={result[s.id] >= LABEL_MIN ? 'visually-hidden' : ''}>{fmt(result[s.id], 0)}&nbsp;%</strong>
          </li>
        ))}
      </ul>
    </div>
  )
}

export default function WinnersPanel({ scenario, run, result, year, isReference, studentNote }) {
  const last = lastValidYear(run)
  const stopYear = Number.isFinite(last) ? last + 1 : null
  const scale = changeExtent(scenario, ['by_age', 'by_type'])
  const rowsOf = (list) =>
    (result[list] ?? []).map((row) => ({ row, range: bandRange(scenario, year, list, row.id) }))
  const pair = (field, refField) => [
    ...(isReference
      ? []
      : [{ id: 'reform', label: 'Avec réforme', color: COLORS.reform, points: householdPoints(run, field), stopYear }]),
    {
      id: 'reference',
      label: 'Sans réforme',
      color: COLORS.reference,
      dash: '6 4',
      points: householdPoints(run, refField),
    },
  ]
  // Same reform, but counted with the poverty line of the no-reform France
  const fixedLine = isReference ? [] : householdPoints(run, 'poverty_fixed_pct')
  const poverty = [
    ...pair('poverty_pct', 'poverty_ref_pct'),
    ...(fixedLine.length
      ? [
          {
            id: 'fixed',
            label: 'Avec réforme, seuil inchangé',
            color: COLORS.reform,
            dash: '2 4',
            points: fixedLine,
            stopYear,
          },
        ]
      : []),
  ]
  const years = Object.keys(run.households ?? {}).map(Number).filter((y) => y > 2026 && y <= last)
  return (
    <>
      {!isReference && (
        <>
          <p>
            Sur 100 habitants, combien voient leur niveau de vie changer en {year}, par rapport à la même année sans
            réforme ?
          </p>
          <ShareBar result={result} />
          <DataTable
            summary="Voir les autres années"
            caption="Part des habitants qui gagnent ou perdent plus de 1 % de niveau de vie"
            rows={years}
            columns={[
              { label: 'Année', value: (y) => y },
              ...SHARES.map((s) => ({ label: s.label, value: (y) => `${fmt(run.households[y][s.id], 0)}\u00a0%` })),
            ]}
          />
          <div className="hh-chart-grid">
            <ChangeBars caption={`Selon l'âge, en ${year}`} head="Âge" scale={scale} rows={rowsOf('by_age')} />
            <ChangeBars caption={`Selon le ménage, en ${year}`} head="Ménage" scale={scale} rows={rowsOf('by_type')} />
          </div>
          <p className="muted-note">
            Ce sont des moyennes : dans chaque groupe, certains gagnent et d&apos;autres perdent. Les petits groupes,
            comme les parents seuls, reposent sur moins de ménages simulés : leurs chiffres sont moins sûrs. Trait
            clair : de la fourchette prudente à l&apos;ambitieuse. Il ne compte pas le hasard du tirage des ménages.
          </p>
        </>
      )}
      <div className="hh-chart-grid">
        <div className="hh-part">
          <LineChart
          title={`Taux de pauvreté${studentNote ? ' *' : ''}`}
          unit="%"
          series={poverty}
          year={year}
          markers
          minSpan={3}
          note={`Part des habitants sous 60 % du niveau de vie médian. Si le niveau médian monte, le seuil monte aussi.${
            fixedLine.length ? ' « Seuil inchangé » : on garde le seuil de la France sans réforme.' : ''
          } L'axe ne part pas de zéro.`}
        />
          {studentNote && (
            <p className="hh-note">
              <strong>* Pauvreté et étudiants.</strong> {studentNote}
            </p>
          )}
        </div>
        <LineChart
          title="Inégalités : indice de Gini"
          unit=""
          digits={3}
          series={pair('gini', 'gini_ref')}
          year={year}
          markers
          minSpan={0.03}
          note="0 : tout le monde a le même niveau de vie. 1 : une seule personne a tout. L'axe ne part pas de zéro."
        />
      </div>
    </>
  )
}
