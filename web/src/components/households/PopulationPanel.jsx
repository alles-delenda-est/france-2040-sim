// 5. Who lives in France over time, without reform.

import { fmt } from '../../format.js'
import LineChart from './LineChart.jsx'
import { COLORS } from './data.js'

const line = (rows, field, label, color = COLORS.people, dash) => ({
  id: field,
  label,
  color,
  dash,
  points: rows.filter((r) => typeof r[field] === 'number').map((r) => ({ x: r.year, y: r[field] })),
})

const people = (v) => `${fmt(v)}\u00a0personne${Number(v.toFixed(1)) >= 2 ? 's' : ''}`

export default function PopulationPanel({ population, year }) {
  const [first, last] = [population[0], population[population.length - 1]]
  return (
    <>
      <p>
        De {first.year} à {last.year}, la France passe de {fmt(first.persons_m)} à{' '}
        <strong>{fmt(last.persons_m)} millions</strong> d&apos;habitants, et de {fmt(first.households_m)} à{' '}
        {fmt(last.households_m)} millions de ménages. Pour un retraité, il y a{' '}
        {people(first.working_m / first.retired_m)} en emploi en {first.year}, et{' '}
        <strong>{people(last.working_m / last.retired_m)}</strong> en {last.year}.
      </p>
      <p className="muted-note">
        Ces chiffres sont ceux de la France sans réforme, hors maisons de retraite et autres foyers collectifs. Est
        « en emploi » toute personne ayant travaillé dans l&apos;année.
      </p>
      <div className="hh-chart-grid">
        <LineChart
          title="En emploi et à la retraite"
          unit="millions"
          zero
          series={[
            line(population, 'working_m', 'En emploi'),
            line(population, 'retired_m', 'À la retraite', COLORS.retired, '7 4'),
          ]}
          year={year}
        />
        <LineChart
          title="Habitants de 65 ans et plus"
          unit="%"
          zero
          series={[line(population, 'over_65_pct', 'Part des habitants')]}
          year={year}
        />
        <LineChart
          title="Ménages d'une seule personne"
          unit="%"
          zero
          series={[line(population, 'alone_pct', 'Part des ménages')]}
          year={year}
        />
      </div>
    </>
  )
}
