// Living standard once rent is paid. The usual measure leaves rent out: when rents fall, it only shows what
// landlords lose.

import { fmt } from '../../format.js'
import { eur, eurChange, pct } from './data.js'
import { PlainTable } from './DataTable.jsx'

export default function AfterRent({ result, today, year }) {
  const after = result.after_rent
  if (!after) return null
  const rows = [
    { label: 'Avant le loyer', ref: result.median_ref, now: result.median, start: today?.median_ref },
    { label: 'Après le loyer', ref: after.median_ref, now: after.median, start: today?.after_rent?.median_ref },
    {
      label: 'Après le loyer, locataires seulement',
      ref: after.median_tenants_ref,
      now: after.median_tenants, // no comparison with 2026: tenants are not the same people
    },
  ]
  return (
    <>
      <div className="hh-subhead">
        <h4>Et une fois le loyer payé ?</h4>
      </div>
      <p>
        {after.private_rent_change_pct < 0 ? (
          <>
            Avec plus de logements construits, les loyers du privé baissent de{' '}
            <strong>{fmt(-after.private_rent_change_pct)}&nbsp;%</strong> en {year} par rapport à l&apos;absence de
            réforme. Les locataires paient {fmt(after.saved_by_tenants_md)}&nbsp;Md€ de moins par an ; ceux qui leur louent
            reçoivent moins.
          </>
        ) : (
          'Ce paquet ne change pas les loyers dans ce calcul.'
        )}
      </p>
      <PlainTable
        caption={`Niveau de vie au milieu de la population en ${year}, euros par an`}
        rows={rows}
        columns={[
          { label: 'Mesure', value: (r) => r.label },
          { label: 'Sans réforme', value: (r) => eur(r.ref) },
          { label: 'Avec réforme', value: (r) => eur(r.now) },
          { label: 'Écart', value: (r) => eurChange(r.now - r.ref) },
          { label: 'Par rapport à 2026', value: (r) => (r.start ? pct(100 * (r.now / r.start - 1)) : '–') },
        ]}
      />
      <p className="muted-note">
        Sans les charges, et sans les remboursements des propriétaires. Les étudiants qui vivent seuls ne sont pas
        comptés. Loyers calculés d&apos;après les revenus : ce n&apos;est pas une mesure des loyers réels de chacun.
      </p>
    </>
  )
}
