// Living standard once rent, or the payment on the home loan, is paid. The usual measure leaves both out: when
// homes get cheaper, it only shows what landlords lose.

import { useState } from 'react'
import { fmt } from '../../format.js'
import { eur, eurChange, pct } from './data.js'
import { PlainTable } from './DataTable.jsx'

// Why homes cost less, in words
function because(after) {
  const land = after.home_price_land_tax_pct < 0
  const homes = after.private_rent_change_pct < 0
  if (land && homes) return 'parce qu’on en construit plus et parce que l’acheteur déduit du prix la taxe sur le sol qu’il paiera'
  return land ? 'parce que l’acheteur déduit du prix la taxe sur le sol qu’il paiera' : 'parce qu’on en construit plus'
}

export default function AfterRent({ result, today, year, lastSoundYear }) {
  // Option, off by default: home loans that follow the State's borrowing rate
  const [follow, setFollow] = useState(false)
  if (!result.after_rent) return null
  // After a restructuring of the debt without reform, its rate has no meaning
  const offered = result.after_rent_if_rates_follow && (!lastSoundYear || year <= lastSoundYear)
  const on = follow && offered
  const after = on ? result.after_rent_if_rates_follow : result.after_rent
  const rows = [
    { label: 'Avant le loyer ou le prêt', ref: result.median_ref, now: result.median, start: today?.median_ref },
    { label: 'Après le loyer ou le prêt', ref: after.median_ref, now: after.median, start: today?.after_rent?.median_ref },
    {
      label: 'Locataires seulement, après le loyer',
      ref: after.median_tenants_ref,
      now: after.median_tenants, // no comparison with 2026: tenants are not the same people
    },
    ...(after.median_buyers != null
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
          </>
        ) : (
          'Ce paquet ne change pas les loyers dans ce calcul.'
        )}
      </p>
      {after.home_price_change_pct < 0 && (
        <p>
          Le prix des logements est plus bas de <strong>{fmt(-after.home_price_change_pct)}&nbsp;%</strong>,{' '}
          {because(after)}. Ceux qui ont acheté depuis 2027 remboursent{' '}
          <strong>{fmt(after.saved_by_buyers_md)}&nbsp;Md€</strong> de moins par an. En contrepartie, les logements que
          possèdent les ménages valent {fmt(-after.property_value_change_md, 0)}&nbsp;Md€ de moins : une perte pour ceux
          qui vendent sans racheter et pour les héritiers.
        </p>
      )}
      {offered && (
        <label className="hh-check">
          <input type="checkbox" checked={follow} onChange={(e) => setFollow(e.target.checked)} />{' '}
          Et si les taux des prêts immobiliers suivaient ceux de l&apos;État ?
        </label>
      )}
      {on && (
        <p className="muted-note" role="status">
          Hypothèse : le taux des nouveaux prêts monte autant que celui auquel l&apos;État emprunte, avec et sans réforme.
          Les prix, eux, ne réagissent pas : c&apos;est une borne haute, car des taux plus élevés les feraient sans doute
          baisser.
        </p>
      )}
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
        Sans les charges. Une partie des mensualités est une épargne, qui ne se voit pas ici. Les étudiants qui vivent seuls ne sont pas
        comptés. Loyers et mensualités calculés d&apos;après les revenus : ce ne sont pas ceux de chacun.
      </p>
    </>
  )
}
