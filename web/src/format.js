// Shared by the sensitivity tables.

export function fmt(v, digits = 1) {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '–'
  const r = Number(v.toFixed(digits))
  return (Object.is(r, -0) ? 0 : r).toLocaleString('fr-FR', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

export const BAND_LABELS = { prudent: 'prudente', central: 'centrale', ambitieux: 'ambitieuse' }

// Debt is floored at zero: show the surplus beyond it, or options would look identical
export const fmtDebt = (y) =>
  y?.debt_pct_gdp < 0.05 && y?.surplus_beyond_zero_debt_md > 0
    ? `0 (excédent ${fmt(y.surplus_beyond_zero_debt_md, 0)} Md€)`
    : fmt(y?.debt_pct_gdp)

export const yearOf = (h, year) =>
  Array.isArray(h?.years) ? h.years.find((y) => y.year === year) ?? null : null
