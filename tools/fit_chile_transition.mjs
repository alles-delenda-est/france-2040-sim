// Recomputes the Chile-mode ratios of src/france_2040/macro/pensions.py from CapiModel.
// Usage: node tools/fit_chile_transition.mjs <CapiModel folder> <Équinoxe savings here, bn €>
// Method: docs/PENSION_TRANSITION_CALIBRATION.md. Prints one line per year.
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const [folder, equinoxeArg] = process.argv.slice(2)
const equinoxe = Number(equinoxeArg)
if (!folder || !(equinoxe >= 0)) {
  console.error('Usage: node tools/fit_chile_transition.mjs <CapiModel folder> <Équinoxe savings, bn €>')
  process.exit(2)
}
const load = (file) => import(pathToFileURL(resolve(folder, 'src', file)).href)
const { runSimulation } = await load('simulation-engine.js')
const { SIMPLE_BASE } = await load('reforms.js')

const rows = runSimulation({
  ...SIMPLE_BASE('chili_finance', 'neutre'),
  fiscalTransferMode: 'none', // the State's transfer stays inside general government
  S0_irDeduction: 0, // the end of the 10 % pension allowance is a lever of its own here
})
// Same growth rates as macro/pensions.py: 2.0 % inflation, wages +0.7 %, GDP +1.1 %
const diverted = (year) => 440 * 1.027 ** (year - 2026) * 0.81
const equinoxeHere = (year) => equinoxe * Math.min((year - 2026) / 10, 1) * 1.031 ** (year - 2026)

let debtBefore = 0
console.log('year  cost   levy   debt (bn €)  rate')
for (const r of rows) {
  const levies = r.levy_t + r.tauKLevy_t + r.surplusLevy_t
  // Financing need before levies and interest, without the sales of social housing
  const need = r.D_t - debtBefore + levies - r.debtInterest_t + r.H_t_proceeds
  debtBefore = r.D_t
  if (r.year < 2027 || r.year > 2075) continue
  const cost = (need + equinoxeHere(r.year)) / diverted(r.year)
  const cells = [cost.toFixed(3), (levies / diverted(r.year)).toFixed(3), r.D_t.toFixed(0).padStart(8), r.r_d_t.toFixed(4)]
  console.log(r.year, cells.join('  '))
}
