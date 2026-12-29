// Living standard once rent, or the payment on the home loan, is paid. The usual measure leaves both out: when
// homes get cheaper, it only shows what landlords lose.

import { fmt } from '../../format.js'
import { eur, eurChange, pct } from './data.js'
import { PlainTable } from './DataTable.jsx'

export default function AfterRent({ result, today, year }) {
  const after = result.after_rent
  if (!after) return null
  const rows = [
    { label: 'Avant le loyer ou le prêt', ref: result.median_ref, now: result.median, start: today?.median_ref },
    { label: 'Après le loyer ou le prêt', ref: after.median_ref, now: after.median, start: today?.after_rent?.median_ref },
    {
      label: 'Locataires seulement, après le loyer',
      ref: after.median_tenants_ref,
      now: after.median_tenants, // no comparison with 2026: tenants are not the same people
    },
    ...(after.median_buyers
      ? [
          {
            label: 'Ceux qui ont acheté depuis 2027, après leur mensualité',
            ref: after.median_buyers_ref,
            now: after.median_buyers,
          },
        ]
      : []),
  ]
  return (
    <>
      <div className="hh-subhead">
        <h4>Et une fois le loyer ou le prêt payé ?</h4>
      </div>
      <p>
        {after.private_rent_change_pct < 0 ? (
          <>
            Avec plus de logements construits, les loyers du privé baissent de{' '}
            <strong>{fmt(-after.private_rent_change_pct)}&nbsp;%</strong> en {year} par rapport à l&apos;absence de
            réforme. Les locataires paient {fmt(after.saved_by_tenants_md)}&nbsp;Md€ de moins par an ; ceux qui leur louent
            reçoivent moins.
            {after.home_price_change_pct < 0 && (
              <>
                {' '}
                Le prix des logements baisse d&apos;autant : ceux qui ont acheté depuis 2027 remboursent{' '}
                <strong>{fmt(after.saved_by_buyers_md)}&nbsp;Md€</strong> de moins par an. En contrepartie, les logements
                que possèdent les ménages valent {fmt(-after.property_value_change_md, 0)}&nbsp;Md€ de moins : une perte
                pour ceux qui vendent sans racheter et pour les héritiers.
              </>
            )}
          </>
        ) : (
          'Ce paquet ne change ni les loyers ni le prix des logements dans ce calcul.'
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
        Sans les charges. Une partie des mensualités est une épargne, qui ne se voit pas ici. Ni l&apos;effet des taux
        d&apos;intérêt ni celui de la taxe sur la valeur du sol sur les prix ne sont comptés. Les étudiants qui vivent seuls ne sont pas
        comptés. Loyers et mensualités calculés d&apos;après les revenus : ce ne sont pas ceux de chacun.
      </p>
    </>
  )
}
