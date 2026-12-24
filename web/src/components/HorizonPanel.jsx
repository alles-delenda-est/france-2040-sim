// The package at a glance: public balance, debt and GDP after 1, 5, 10 and 30 years, against no
// reform, for the selected band and financing. The base year (2026) is before any reform.

import { BAND_LABELS, crisisText, fmt, fmtDebt } from '../format.js'

const BASE_YEAR = 2026
const HORIZONS = [1, 5, 10, 30]
const signed = (v, digits = 1) => (typeof v === 'number' && Number(v.toFixed(digits)) > 0 ? '+' : '') + fmt(v, digits)

export default function HorizonPanel({ result, reference, band, isReference }) {
  const [rows, referenceRows] = [result?.apu_rows, reference?.apu_rows]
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
                  {fmtDebt(row, result, 0)}
                  {!isReference && ` (${fmtDebt(ref, reference, 0)})`}
                </td>
                {!isReference && <td>{signed(100 * (row.gdp_md / ref.gdp_md - 1))} %</td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {(crisisText(result) || crisisText(reference)) && (
        <p>
          <strong>Dette :</strong> {crisisText(result) ?? 'pas de restructuration forcée d’ici 2056'}
          {!isReference && ` ; sans réforme, ${crisisText(reference) ?? 'pas de restructuration forcée d’ici 2056'}`}.
        </p>
      )}
      <small className="muted-note">
        La plupart des mesures montent en charge sur quatre ans, et leurs effets sur la croissance sur huit
        à seize ans : le résultat à un an dit peu de chose de l&apos;effet final. À 30 ans, c&apos;est un ordre de
        grandeur, pas une prévision.
      </small>
    </section>
  )
}
