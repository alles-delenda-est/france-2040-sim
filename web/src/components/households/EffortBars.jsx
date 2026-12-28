// Who bears the measures once they are in place, before growth and pay react.

import { fmt } from '../../format.js'
import { COLORS } from './data.js'
import { list, savingsOn } from './PackageWords.jsx'

const PAYERS = [
  { id: 'households_md', label: 'Ménages', text: 'impôts en plus, pensions et aides en moins' },
  { id: 'services_md', label: 'Services publics', text: null },
  { id: 'companies_md', label: 'Entreprises', text: 'cotisations et impôts' },
  { id: 'other_md', label: 'Autres', text: 'TVA des administrations, taxe sur le sol des entreprises, écarts de calcul' },
]

const amount = (v) => `${fmt(Math.abs(v), 0)}\u00a0Md€`

export default function EffortBars({ effort, year, levers }) {
  if (!effort) return null
  const rows = PAYERS.filter((p) => typeof effort[p.id] === 'number')
  const savings = savingsOn(levers ?? {})
  const services = `économies prévues${savings.length ? ` sur ${list(savings)}` : ''}`
  const most = Math.max(...rows.map((p) => Math.abs(effort[p.id])), 1e-9)
  return (
    <>
      <div className="hh-subhead">
        <h4>Qui supporte l&apos;effort, en {year}</h4>
      </div>
      <p>
        Effort total : <strong>{amount(effort.total_md)} par an</strong> ({fmt(effort.total_pct_gdp)}&nbsp;% du PIB), avant que
        la croissance et les salaires réagissent.
      </p>
      <ul className="hh-chances">
        {rows.map((p) => {
          const v = effort[p.id]
          return (
            <li key={p.id}>
              <span>{p.label}</span>
              <strong>
                {v < 0 ? 'reçoivent' : 'supportent'} {amount(v)}
              </strong>
              <span className="hh-chance-bar" aria-hidden="true">
                <span
                  style={{ width: `${(100 * Math.abs(v)) / most}%`, background: v < 0 ? COLORS.gain : COLORS.loss }}
                />
              </span>
              <small className="muted-note">{p.text ?? services}</small>
            </li>
          )
        })}
      </ul>
      <p className="hh-note">
        <strong>Les services publics réduits ne sont pas dans les revenus ci-dessus.</strong> Un hôpital ou une mairie avec
        moins de moyens ne se voit pas dans ces chiffres, même si les habitants le ressentent. Montants à la taille du
        PIB de 2026.
      </p>
    </>
  )
}
