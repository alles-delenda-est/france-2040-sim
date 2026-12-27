/** The figures behind a chart, folded under it. `columns`: [{ label, value(row) }], first = row title. */
export default function DataTable({ caption, columns, rows, summary = 'Voir les chiffres' }) {
  const [head, ...rest] = columns
  return (
    <details className="hh-details">
      <summary>
        {summary}
        <span className="visually-hidden"> : {caption}</span>
      </summary>
      <div className="table-scroll hh-table-box" tabIndex={0} role="region" aria-label={caption}>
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
      </div>
    </details>
  )
}
