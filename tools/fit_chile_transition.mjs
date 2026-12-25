// Recomputes the Chile-mode ratios of src/france_2040/macro/pensions.py from CapiModel.
// Usage (Node 22.15 or later):
//   node tools/fit_chile_transition.mjs <CapiModel folder> <Équinoxe 2025 savings here, bn €>
// It runs the code in that folder: use only a CapiModel checkout you trust.
// Method: docs/PENSION_TRANSITION_CALIBRATION.md. Prints one line per year.
import { registerHooks } from 'node:module'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const [folder, equinoxeArg] = process.argv.slice(2)
const equinoxe = equinoxeArg ? Number(equinoxeArg) : NaN
if (!folder || !(equinoxe >= 0)) {
  console.error('Usage: node tools/fit_chile_transition.mjs <CapiModel folder> <Équinoxe 2025 savings, bn €>')
  process.exit(2)
}
const stop = (message) => { console.error(message); process.exit(1) }

// CapiModel's own State transfer is 50 bn € and fades out. Here the State must keep paying what it pays
// without the reform, so the transfer is read from a list, by year. Changed in memory only.
const TRANSFER = 'fiscalTransfer_t = (cfg.fiscalTransferBase ?? 50) * legacyFrac_t * I_factor_t;'
registerHooks({
  load(url, context, nextLoad) {
    const loaded = nextLoad(url, context)
    if (!url.endsWith('/simulation-engine.js')) return loaded
    const parts = String(loaded.source).split(TRANSFER)
    if (parts.length !== 2) stop('This CapiModel version computes the State transfer differently: check the fit.')
    return { ...loaded, source: parts.join('fiscalTransfer_t = cfg.transferByYear.get(cfg.Y0 + t);') }
  },
})
const load = (file) => import(pathToFileURL(resolve(folder, 'src', file)).href)
const { runSimulation, DEFAULT_CONFIG } = await load('simulation-engine.js')
const { SIMPLE_BASE } = await load('reforms.js')
// Before CapiModel #78 the pension allowance was also counted in A0, which this fit does not remove
if (!('S0_irDeduction' in DEFAULT_CONFIG) || 'A0' in DEFAULT_CONFIG) {
  stop('This CapiModel version counts the pension allowance differently: check the fit.')
}

// need: money to find each year, before levies, interest and sales of social housing
function run(reform, settings) {
  let debtBefore = 0
  return new Map(runSimulation({ ...SIMPLE_BASE(reform, 'neutre'), ...settings }).map((r) => {
    const levies = r.levy_t + r.tauKLevy_t + r.surplusLevy_t
    const need = r.D_t - debtBefore + levies - r.debtInterest_t + r.H_t_proceeds
    debtBefore = r.D_t
    return [r.year, { need, levies, debt: r.D_t, contributions: r.C_s_t + r.C_e_t }]
  }))
}
// Pensions minus contributions, no reform: the State pays it today, so it is in the no-reform deficit
const today = run('actuel', { fiscalTransferMode: 'none' })
const transferByYear = new Map([...today].map(([year, r]) => [year, r.need]))
// The end of the 10 % pension allowance is a lever of its own in this model: S0_irDeduction 0
const S0_irDeduction = 0
const whole = run('chili_finance', { S0_irDeduction, fiscalTransferMode: 'none' })
const chile = run('chili_finance', { S0_irDeduction, fiscalTransferMode: 'full', transferByYear })

// CapiModel's growth rates: 2.0 % inflation, wages +0.7 %, GDP +1.1 %. The ratios are shares of the diverted
// contributions; macro/pensions.py applies them to its own, slower GDP
const diverted = (year) => 440 * 1.027 ** (year - 2026) * 0.81
const equinoxeHere = (year) => equinoxe * Math.min((year - 2026) / 10, 1) * 1.031 ** (year - 2026)

console.log('year   cost   levy | bn €: whole bill  paid today   cost  levies   debt')
for (let year = 2027; year <= 2075; year++) {
  const paidToday = today.get(year).need
  const cost = whole.get(year).need - paidToday
  const { levies, debt } = chile.get(year)
  const ratios = [(cost + equinoxeHere(year)) / diverted(year), levies / diverted(year)]
  const amounts = [whole.get(year).need, paidToday, cost, levies, debt].map((x) => x.toFixed(0).padStart(8))
  console.log(year, ratios.map((x) => x.toFixed(3).padStart(6)).join(' '), '|', amounts.join(' '))
}
