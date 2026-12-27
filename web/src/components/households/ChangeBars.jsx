// Change in living standard, one bar per group: right of zero = more, left = less. A real table, so
// the figures are read without the bars. The thin line spans the prudent and ambitious bands.

import { fmt } from '../../format.js'
import { COLORS, eur, eurChange, fragile, groupLabel, hidden, pct } from './data.js'

export default function ChangeBars({ caption, head, rows, scale, withEuros = false, marks = {} }) {
  const place = (v) => (100 * (v - scale.min)) / (scale.max - scale.min)
  return (
    <table className="hh-bars">
      <caption>{caption}</caption>
      <thead>
        <tr>
          <th scope="col">{head}</th>
          <th className="hh-bar-cell" aria-hidden="true">
            <span className="hh-bar-area hh-bar-axis">
              {scale.ticks.map((t) => (
                <span key={t} style={{ left: `${place(t)}%` }} className={t === 0 ? 'is-zero' : ''}>
                  {fmt(t, scale.digits)}
                </span>
              ))}
            </span>
          </th>
          <th scope="col">{withEuros ? 'Écart par an' : 'Écart'}</th>
        </tr>
      </thead>
      <tbody>
        {rows.map(({ row, range, separate }) => {
          if (hidden(row))
            return (
              <tr key={row.id}>
                <th scope="row">{groupLabel(row.id)}</th>
                <td colSpan={2} className="hh-too-few">
                  Trop peu de ménages simulés : pas de chiffre.
                </td>
              </tr>
            )
          const [from, to] = [place(Math.min(0, row.change_pct)), place(Math.max(0, row.change_pct))]
          const up = row.change_pct >= 0
          return (
            <tr key={row.id} className={separate ? 'is-separate' : ''}>
              <th scope="row">
                {groupLabel(row.id)}
                {marks[row.id]}
                {fragile(row) && <small> (fragile)</small>}
                {withEuros && <small className="hh-level">{eur(row.income_ref)}</small>}
              </th>
              <td className="hh-bar-cell" aria-hidden="true">
                <span className="hh-bar-area">
                  {scale.ticks.map((t) => (
                    <span
                      key={t}
                      className={t === 0 ? 'hh-bar-zero' : 'hh-bar-grid'}
                      style={{ left: `${place(t)}%` }}
                    />
                  ))}
                  <span
                    className={`hh-bar ${up ? 'is-up' : 'is-down'}`}
                    style={{
                      left: `${from}%`,
                      width: `${to - from}%`,
                      background: up ? COLORS.gain : COLORS.loss,
                    }}
                  />
                  {range && (
                    <span
                      className="hh-whisker"
                      style={{ left: `${place(range.low)}%`, width: `${place(range.high) - place(range.low)}%` }}
                    />
                  )}
                </span>
              </td>
              <td>
                <strong>{pct(row.change_pct)}</strong>
                {range && (
                  <span className="visually-hidden">
                    {' '}
                    (de {pct(range.low)} à {pct(range.high)} selon la fourchette)
                  </span>
                )}
                {withEuros && <small className="hh-level">{eurChange(row.income - row.income_ref)}</small>}
              </td>
            </tr>
          )
        })}
      </tbody>
    </table>
  )
}
