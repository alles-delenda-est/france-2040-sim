// The package at a glance: public balance, debt and GDP after 1, 5, 10 and 30 years, against no
// reform, for the selected band and financing. The base year (2026) is before any reform.

import { BAND_LABELS, fmt } from '../format.js'

const BASE_YEAR = 2026
const HORIZONS = [1, 5, 10, 30]
const signed = (v, digits = 1) => (typeof v === 'number' && Number(v.toFixed(digits)) > 0 ? '+' : '') + fmt(v, digits)

// Debt stops at zero: say how much has been saved beyond it, or scenarios would look identical
const debt = (row) =>
  row.debt_pct_gdp < 0.05 && row.surplus_beyond_zero_debt_md > 0
    ? `0, plus ${fmt(row.surplus_beyond_zero_debt_md, 0)} Md€ de réserves`
    : fmt(row.debt_pct_gdp, 0)

export default function HorizonPanel({ rows, referenceRows, band, isReference }) {
  if (!Array.isArray(rows) || !Array.isArray(referenceRows)) return null
  const at = (list, year) => list.find((r) => r.year === year)
  const lines = HORIZONS.map((n) => {
    const year = BASE_YEAR + n
    return { n, year, row: at(rows, year), ref: at(referenceRows, year) }
  }).filter((l) => l.row && l.ref)
  if (lines.length === 0) return null
  return (
    <section className="risk-premium" aria-labelledby="horizon-title">
      <h3 id="horizon-title">Dans 1, 5, 10 et 30 ans</h3>
      <div className="table-scroll">
        <table className="reference-table">
          <caption>
            Bande {BAND_LABELS[band] ?? band}. Solde et dette en % du PIB
            {!isReference && ' ; entre parenthèses, sans réforme'}
          </caption>
          <thead>
            <tr>
              <th scope="col">Horizon</th>
              <th scope="col">Solde public</th>
              <th scope="col">Dette publique</th>
              {!isReference && <th scope="col">PIB, écart avec l&apos;absence de réforme</th>}
            </tr>
          </thead>
          <tbody>
            {lines.map(({ n, year, row, ref }) => (
              <tr key={year}>
                <th scope="row">
                  {n} an{n > 1 ? 's' : ''} ({year})
                </th>
                <td>
                  {signed(row.maastricht_balance_pct_gdp)}
                  {!isReference && ` (${signed(ref.maastricht_balance_pct_gdp)})`}
                </td>
                <td>
                  {debt(row)}
                  {!isReference && ` (${fmt(ref.debt_pct_gdp, 0)})`}
                </td>
                {!isReference && <td>{signed(100 * (row.gdp_md / ref.gdp_md - 1))} %</td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <small className="muted-note">
        La plupart des mesures montent en charge sur quatre ans, et leurs effets sur la croissance sur huit
        ans environ : le résultat à un an dit peu de chose de l&apos;effet final. À 30 ans, c&apos;est un ordre de
        grandeur, pas une prévision.
      </small>
    </section>
  )
}
