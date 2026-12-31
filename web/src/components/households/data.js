// Reads web/public/data/dynamic.json (written by `python -m france_2040.dynamic.cli`) for the
// section « Les ménages jusqu'en 2056 ». No figure is made up here: what is missing stays missing.

import { useEffect, useState } from 'react'
import { fmt, signed } from '../../format.js'

export const COLORS = {
  reform: '#2dd4bf', // same teal and grey as the other charts of the Atlas
  reference: '#94a3b8',
  older: '#338ced',
  gain: '#14a89a',
  loss: '#e76624',
  same: '#64748b',
  people: '#9887ef', // population: neither with nor without reform
  retired: '#d28e05',
}

const isNumber = (v) => typeof v === 'number' && Number.isFinite(v)

export const PARTS = [
  { id: 'impots_directs', short: 'Impôts', label: 'Impôts et cotisations payés directement' },
  { id: 'tva', short: 'TVA', label: 'TVA payée sur les achats' },
  { id: 'pensions', short: 'Retraites', label: 'Pensions de retraite' },
  {
    id: 'age_legal',
    short: 'Âge',
    label: 'Départ à la retraite plus tard : pension en moins, salaire ou aide à la place',
  },
  { id: 'prestations', short: 'Aides', label: 'Aides pour la famille, le logement et les bas revenus' },
  { id: 'salaires_emplois', short: 'Travail', label: 'Salaires et emplois' },
  { id: 'loyers_recus', short: 'Loyers', label: 'Loyers reçus par ceux qui louent un logement, après impôts' },
]

export const TOP_IDS = ['top_1', 'top_0_1']

export const GROUP_LABELS = {
  top_1: '1 % du haut',
  top_0_1: '0,1 % du haut',
  moins_30: 'Moins de 30 ans',
  '30_49': '30 à 49 ans',
  '50_64': '50 à 64 ans',
  '65_plus': '65 ans et plus',
  seul: 'Personne seule',
  monoparental: 'Parent seul',
  couple_sans_enfant: 'Couple sans enfant',
  couple_1_2: 'Couple, 1 ou 2 enfants',
  couple_3_plus: 'Couple, 3 enfants ou plus',
}

export const groupLabel = (id) => {
  const tenth = /^D(\d+)$/.exec(id)?.[1]
  if (tenth) return `${tenth}${tenth === '1' ? 'er' : 'e'} dixième`
  return GROUP_LABELS[id] ?? id
}

/** The parts present in the file for these rows. */
export const partsIn = (rows) => PARTS.filter((p) => rows.some((r) => isNumber(r.parts_pct?.[p.id])))

export const pct = (v, digits = 1) => (isNumber(v) ? `${signed(v, digits)}\u00a0%` : '–')
/** Euros a year, rounded to 10 € below 10,000 € and to 100 € above: the model is no finer than that. */
const roundEur = (v) => {
  const step = Math.abs(v) < 10_000 ? 10 : 100
  return Math.round(v / step) * step
}
export const eur = (v) => (isNumber(v) ? `${fmt(roundEur(v), 0)}\u00a0€` : '–')
export const eurChange = (v) => (isNumber(v) ? `${signed(roundEur(v), 0)}\u00a0€` : '–')

// The project never shows a group described by fewer than 30 simulated households
export const MIN_RECORDS = 30
export const FRAGILE_RECORDS = 300
export const hidden = (row) => isNumber(row?.n) && row.n < MIN_RECORDS
export const fragile = (row) => isNumber(row?.n) && row.n >= MIN_RECORDS && row.n < FRAGILE_RECORDS

/** The parts of the change for one tenth, with what they leave unexplained as « autres ». */
export const partsOf = (row, parts) => {
  const known = parts.map((p) => row.parts_pct?.[p.id])
  const sum = known.filter(isNumber).reduce((a, b) => a + b, 0)
  const rest = isNumber(row.change_pct) ? row.change_pct - sum : 0
  return { known, rest: Math.abs(rest) < 0.05 ? 0 : rest }
}

/** Last year that may be drawn for a run: the one before the debt is restructured. */
export const lastValidYear = (run) => {
  const rows = run?.path ?? []
  const stop = rows.find((r) => r.valid === false)
  const limits = [stop?.year, run?.restructuring_year].filter(isNumber).map((y) => y - 1)
  return limits.length ? Math.min(...limits) : Infinity
}

/** Points of one field of a path, without the years after a restructuring. */
export const pathPoints = (rows, field, last = Infinity) =>
  (rows ?? [])
    .filter((r) => r.valid !== false && r.year <= last && isNumber(r[field]))
    .map((r) => ({ x: r.year, y: r[field] }))

/** One figure of the household results over the evaluation years. */
export const householdPoints = (run, field, last = lastValidYear(run)) =>
  Object.entries(run?.households ?? {})
    .map(([year, h]) => ({ x: Number(year), y: h[field] }))
    .filter((p) => p.x <= last && isNumber(p.y))
    .sort((a, b) => a.x - b.x)

/** Lowest and highest change of a group across the prudent, central and ambitious bands. */
export const bandRange = (scenario, year, list, id) => {
  const values = Object.values(scenario?.bands ?? {})
    .filter((run) => year <= lastValidYear(run))
    .map((run) => run.households?.[year]?.[list]?.find((r) => r.id === id)?.change_pct)
    .filter(isNumber)
  return values.length > 1 ? { low: Math.min(...values), high: Math.max(...values) } : null
}

/** Columns on how sure a row is: records behind it, and gap between the draws when there are several. */
export const precisionColumns = (rows, draws) => [
  ...(rows.some((r) => isNumber(r.n)) ? [{ label: 'Ménages simulés', value: (r) => fmt(r.n, 0) }] : []),
  ...(draws > 1 && rows.some((r) => isNumber(r.change_spread))
    ? [{ label: 'Marge du tirage, en points', value: (r) => fmt(r.change_spread, 1) }]
    : []),
]

/** A scale for every year and band of a package, so that bars can be compared from year to year. */
export const changeExtent = (scenario, lists) => {
  const values = Object.values(scenario?.bands ?? {}).flatMap((run) =>
    Object.entries(run.households ?? {})
      .filter(([year]) => Number(year) <= lastValidYear(run))
      .flatMap(([, h]) => lists.flatMap((l) => (h[l] ?? []).filter((r) => !hidden(r)).map((r) => r.change_pct))),
  )
  return niceScale([0, ...values.filter(isNumber)], { target: 4, minSpan: 2 })
}

/** Round axis bounds and ticks. `minSpan`: do not blow tiny differences up to the full height. */
export function niceScale(values, { target = 4, minSpan = 0 } = {}) {
  let lo = Math.min(...values)
  let hi = Math.max(...values)
  if (!Number.isFinite(lo) || !Number.isFinite(hi)) [lo, hi] = [0, 1]
  const missing = Math.max(minSpan, 1e-6) - (hi - lo)
  if (missing > 0) [lo, hi] = [lo - missing / 2, hi + missing / 2]
  const raw = (hi - lo) / target
  const power = 10 ** Math.floor(Math.log10(raw))
  const step = [1, 2, 2.5, 5, 10].map((m) => m * power).find((s) => s >= raw * 0.999)
  const [first, last] = [Math.floor(lo / step + 1e-9), Math.ceil(hi / step - 1e-9)]
  const ticks = Array.from({ length: last - first + 1 }, (_, i) => (first + i) * step)
  // Digits needed to print the step without rounding it
  const digits = [0, 1, 2, 3].find((d) => Math.abs(step - Number(step.toFixed(d))) < 1e-9) ?? 3
  return { min: ticks[0], max: ticks[ticks.length - 1], ticks, digits }
}

const files = new Map()

/** A data file, or why there is none. A server that answers with its home page counts as « absent ». */
async function read(name, complete) {
  const res = await fetch(`./data/${name}`)
  const type = res.headers.get('content-type') ?? ''
  if (res.status === 404 || (res.ok && type.includes('text/html'))) return { status: 'absent' }
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  const data = await res.json()
  if (!complete(data)) throw new Error('fichier incomplet')
  return { status: 'ready', data }
}

/** { status: 'loading' | 'absent' | 'error' | 'ready', data }. Each file is read once for the page. */
export function useDataFile(name, complete) {
  const [state, setState] = useState({ status: 'loading' })
  useEffect(() => {
    let current = true
    if (!files.has(name))
      files.set(
        name,
        read(name, complete).catch((error) => {
          console.error(`${name} :`, error)
          return { status: 'error' }
        }),
      )
    files.get(name).then((next) => current && setState(next))
    return () => {
      current = false
    }
    // `complete` is a constant of the calling module
  }, [name])
  return state
}

export const NO_REFORM = ['no_reform.json', (d) => Array.isArray(d?.efforts) && Boolean(d?.crisis)]
export const UNCERTAINTY = ['uncertainty.json', (d) => Boolean(d?.packages) && Array.isArray(d?.goals)]
export const THRESHOLDS = ['thresholds.json', (d) => Boolean(d?.rules?.pay) && Boolean(d?.rules?.law)]
export const DYNAMIC = ['dynamic.json', (d) => Boolean(d?.scenarios) && Array.isArray(d?.meta?.eval_years)]
