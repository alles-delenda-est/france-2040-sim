import SlidingBox from './SlidingBox.jsx'

/** A table always in view. `columns`: [{ label, value(row) }], first = row title. */
export function PlainTable({ caption, columns, rows, className }) {
  const [head, ...rest] = columns
  return (
    <SlidingBox label={caption} className={className}>
      <table className="incidence-table hh-table">
        <caption>
          <span>{caption}</span>
        </caption>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c.label} scope="col">
                {c.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              <th scope="row">{head.value(row)}</th>
              {rest.map((c) => (
                <td key={c.label}>{c.value(row)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </SlidingBox>
  )
}

/** The figures behind a chart, folded under it. */
export default function DataTable({ summary = 'Voir les chiffres', ...table }) {
  return (
    <details className="hh-details">
      <summary>
        {summary}
        <span className="visually-hidden"> : {table.caption}</span>
      </summary>
      <PlainTable {...table} className="hh-table-box" />
    </details>
  )
}
