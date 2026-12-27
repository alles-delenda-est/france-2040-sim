// 1. What the package changes for people: standard of living by tenth, and what makes it up.

import { useState } from 'react'
import { fmt, signed } from '../../format.js'
import ChangeBars from './ChangeBars.jsx'
import DataTable from './DataTable.jsx'
import {
  bandRange,
  changeExtent,
  COLORS,
  eur,
  eurChange,
  groupLabel,
  hidden,
  partsIn,
  partsOf,
  pct,
  TOP_IDS,
} from './data.js'

const euros = (row, share) => (share * row.income_ref) / 100

function PartsTable({ rows, parts, unit }) {
  const lines = rows.filter((r) => !hidden(r)).map((row) => ({ row, ...partsOf(row, parts) }))
  const hasRest = lines.some((l) => l.rest !== 0)
  const columns = [...parts, ...(hasRest ? [{ id: 'autres', short: 'Autres', label: 'Autres effets' }] : [])]
  const amount = (row, v) => (unit === 'eur' ? euros(row, v) : v)
  // Bars are compared among the ten tenths; in euros the very top would flatten all the others
  const most = Math.max(
    ...lines
      .filter((l) => !TOP_IDS.includes(l.row.id))
      .flatMap((l) => [...l.known, l.rest].map((v) => Math.abs(amount(l.row, v ?? 0)))),
    1e-9,
  )
  const cell = (row, v) => {
    if (typeof v !== 'number') return '–'
    const share = Math.min(Math.abs(amount(row, v)) / most, 1) * 50
    return (
      <>
        {unit === 'eur' ? eurChange(euros(row, v)).replace('\u00a0€', '') : signed(v, 1)}
        {!TOP_IDS.includes(row.id) && (
          <span className="hh-mini" aria-hidden="true">
            <span
              style={{
                width: `${share}%`,
                left: v < 0 ? `${50 - share}%` : '50%',
                background: v < 0 ? COLORS.loss : COLORS.gain,
              }}
            />
          </span>
        )}
      </>
    )
  }
  return (
    <div className="table-scroll" tabIndex={0} role="region" aria-label="De quoi est fait ce changement">
      <table className="hh-parts">
        <caption className="visually-hidden">
          Ce qui compose le changement, {unit === 'eur' ? 'en euros par an' : 'en % du niveau de vie'}
        </caption>
        <thead>
          <tr>
            <th scope="col">
              <span className="visually-hidden">Dixième</span>
            </th>
            <th scope="col">Total</th>
            {columns.map((c) => (
              <th key={c.id} scope="col">
                {c.short}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {lines.map(({ row, known, rest }) => (
            <tr key={row.id} className={row.id === TOP_IDS[0] ? 'is-separate' : ''}>
              <th scope="row">{groupLabel(row.id).replace(' dixième', '').replace(' du haut', '')}</th>
              <td>
                <strong>
                  {unit === 'eur'
                    ? eurChange(row.income - row.income_ref).replace('\u00a0€', '')
                    : signed(row.change_pct, 1)}
                </strong>
              </td>
              {known.map((v, i) => (
                <td key={parts[i].id}>{cell(row, v)}</td>
              ))}
              {hasRest && <td>{cell(row, rest)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function IncomePanel({ scenario, result, year, isReference, studentNote, incomeWords }) {
  const [unit, setUnit] = useState('pct')
  const rows = result.by_tenth ?? []
  const parts = partsIn(rows)
  const tenths = rows.filter((r) => !TOP_IDS.includes(r.id))
  const mark = studentNote ? { D1: <sup> *</sup> } : {}
  const note = studentNote && (
    <p className="hh-note">
      <strong>* Premier dixième et étudiants.</strong> {studentNote}
    </p>
  )

  if (isReference)
    return (
      <>
        <p>
          Sans réforme, il n&apos;y a pas de changement à montrer. Voici le niveau de vie moyen de chaque dixième
          en {year}. Choisissez un paquet ci-dessus pour voir ce qu&apos;il change.
        </p>
        <table className="hh-bars">
          <caption>{incomeWords}, sans réforme</caption>
          <thead>
            <tr>
              <th scope="col">Dixième de la population</th>
              <th scope="col">Euros par an</th>
            </tr>
          </thead>
          <tbody>
            {rows
              .filter((r) => !hidden(r))
              .map((row) => (
                <tr key={row.id} className={row.id === TOP_IDS[0] ? 'is-separate' : ''}>
                  <th scope="row">
                    {groupLabel(row.id)}
                    {mark[row.id]}
                  </th>
                  <td>{eur(row.income_ref)}</td>
                </tr>
              ))}
          </tbody>
        </table>
        {note}
      </>
    )

  const [first, last] = [tenths[0], tenths[tenths.length - 1]]
  const more = tenths.filter((r) => r.change_pct >= 0.05).length
  const less = tenths.filter((r) => r.change_pct <= -0.05).length
  const equal = tenths.length - more - less
  return (
    <>
      {first && last && (
        <p className="hh-lead">
          En {year}, le niveau de vie du dixième le plus modeste change de <strong>{pct(first.change_pct)}</strong> (
          {eurChange(first.income - first.income_ref)} par an) par rapport à la même année sans réforme. Celui du
          dixième le plus aisé change de <strong>{pct(last.change_pct)}</strong> (
          {eurChange(last.income - last.income_ref)} par an). Sur les {tenths.length} dixièmes, {more}{' '}
          {more > 1 ? 'gagnent' : 'gagne'} en moyenne et {less} {less > 1 ? 'perdent' : 'perd'}
          {equal > 0 && ` ; ${equal} ne change${equal > 1 ? 'nt' : ''} pas`}.
        </p>
      )}
      <ChangeBars
        caption={`Niveau de vie en ${year} : écart avec l'absence de réforme, en %`}
        head="Dixième, niveau sans réforme"
        withEuros
        scale={changeExtent(scenario, ['by_tenth'])}
        marks={mark}
        rows={rows.map((row) => ({
          row,
          range: bandRange(scenario, year, 'by_tenth', row.id),
          separate: row.id === TOP_IDS[0],
        }))}
      />
      <p className="muted-note">
        {incomeWords}. On range les habitants du plus modeste au plus aisé, puis on les partage en dix groupes de même taille.
        Trait clair : de la fourchette prudente à l&apos;ambitieuse. L&apos;échelle ne bouge pas quand vous changez
        d&apos;année. Le 1 % et le 0,1 % du haut font partie du dernier dixième ; leurs revenus reposent sur plus
        d&apos;hypothèses.
      </p>
      {note}

      <div className="hh-subhead">
        <h4>De quoi est fait ce changement, en {year}</h4>
        <div className="filter-pills" role="group" aria-label="Unité">
          {[
            { id: 'pct', label: 'En %' },
            { id: 'eur', label: 'En euros par an' },
          ].map((o) => (
            <button
              key={o.id}
              type="button"
              className={`pill-btn ${unit === o.id ? 'active' : ''}`}
              aria-pressed={unit === o.id}
              onClick={() => setUnit(o.id)}
            >
              {o.label}
            </button>
          ))}
        </div>
      </div>
      <PartsTable rows={rows} parts={parts} unit={unit} />
      <small className="muted-note hh-phone-only">Le tableau glisse sur le côté.</small>
      <p className="muted-note">
        Un signe + veut toujours dire plus d&apos;argent pour le ménage : une hausse de TVA compte donc en moins.{' '}
        {parts.map((p) => `${p.short} : ${p.label[0].toLowerCase()}${p.label.slice(1)}`.replace('tVA', 'TVA')).join('. ')}.
      </p>
      <DataTable
        caption={`Niveau de vie avec et sans réforme en ${year}, euros par an`}
        rows={rows.filter((r) => !hidden(r))}
        columns={[
          { label: 'Groupe', value: (r) => groupLabel(r.id) },
          { label: 'Sans réforme', value: (r) => eur(r.income_ref) },
          { label: 'Avec réforme', value: (r) => eur(r.income) },
          { label: 'Écart', value: (r) => eurChange(r.income - r.income_ref) },
          { label: 'Écart en %', value: (r) => pct(r.change_pct) },
          {
            label: 'Fourchette prudente à ambitieuse',
            value: (r) => {
              const range = bandRange(scenario, year, 'by_tenth', r.id)
              return range ? `${signed(range.low)} à ${pct(range.high)}` : '–'
            },
          },
          ...(typeof rows[0]?.n === 'number' ? [{ label: 'Ménages simulés', value: (r) => fmt(r.n, 0) }] : []),
        ]}
      />
    </>
  )
}
