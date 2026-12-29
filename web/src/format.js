// Shared by the sensitivity tables.

export function fmt(v, digits = 1) {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '–'
  const r = Number(v.toFixed(digits))
  return (Object.is(r, -0) ? 0 : r).toLocaleString('fr-FR', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

// With a plus sign when the rounded figure is above zero
export const signed = (v, digits = 1) =>
  (typeof v === 'number' && Number(v.toFixed(digits)) > 0 ? '+' : '') + fmt(v, digits)

export const BAND_LABELS = { prudent: 'prudente', central: 'centrale', ambitieux: 'ambitieuse' }

// Year of forced debt restructuring (lenders stop) under the usual premium, and if markets panic.
// The model gives no debt or balance after that year: they would have no meaning.
export const crisisText = (r) => {
  const [calm, panic] = [r?.restructuring_year, r?.restructuring_year_if_panic]
  if (calm) {
    const earlier = panic && panic !== calm ? ` (${panic} si les marchés paniquent)` : ''
    return `restructuration forcée vers ${calm}${earlier}`
  }
  return panic ? `restructuration forcée vers ${panic} si les marchés paniquent` : null
}

// Same thing in a table column of its own
export const crisisYears = (r) => {
  const [calm, panic] = [r?.restructuring_year, r?.restructuring_year_if_panic]
  if (calm) return panic && panic !== calm ? `vers ${calm} (${panic} si panique)` : `vers ${calm}`
  return panic ? `non (${panic} si panique)` : 'non'
}

// Debt in % of GDP. Floored at zero: show the surplus beyond it, or options would look identical.
// `r`: the run it belongs to, to name the restructuring year when there is no debt figure.
export const fmtDebt = (y, r, digits = 1) => {
  if (y && y.debt_pct_gdp === null && r?.restructuring_year) return `restructurée vers ${r.restructuring_year}`
  return y?.debt_pct_gdp < 0.05 && y?.surplus_beyond_zero_debt_md > 0
    ? `0 (excédent ${fmt(y.surplus_beyond_zero_debt_md, 0)} Md€)`
    : fmt(y?.debt_pct_gdp, digits)
}

export const yearOf = (h, year) =>
  Array.isArray(h?.years) ? h.years.find((y) => y.year === year) ?? null : null

/** An age in years and whole months: 66.74 -> « 66 ans et 9 mois ». */
export const fmtAge = (v) => {
  const months = Math.round(12 * v)
  return `${Math.floor(months / 12)} ans${months % 12 ? ` et ${months % 12} mois` : ''}`
}
