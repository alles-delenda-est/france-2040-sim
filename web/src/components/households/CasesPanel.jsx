// 2. Typical households: a list to find someone like oneself, and the income of the one chosen.

import { useState } from 'react'
import { BAND_LABELS } from '../../format.js'
import DataTable from './DataTable.jsx'
import LineChart from './LineChart.jsx'
import { COLORS, eur, eurChange, lastValidYear, pct } from './data.js'

export default function CasesPanel({ cases, scenario, statuQuo, casesBand, band, year, isReference }) {
  const [chosen, setChosen] = useState(null)
  const last = lastValidYear(scenario.bands[casesBand])
  const list = (cases ?? [])
    .map((c) => ({ ...c, points: (c.by_scenario?.[scenario.id] ?? []).filter((p) => p.year <= last) }))
    .filter((c) => c.points.length > 0)
  if (list.length === 0) return <p>Pas de ménage type calculé pour ce paquet.</p>
  const current = list.find((c) => c.id === chosen) ?? list[0]
  const at = (c) => c.points.find((p) => p.year === year)
  const change = (p) => (p && p.income_ref ? 100 * (p.income / p.income_ref - 1) : undefined)
  const now = at(current)
  const refStop = statuQuo?.bands?.[casesBand]?.restructuring_year
  const series = [
    ...(isReference
      ? []
      : [
          {
            id: 'reform',
            label: 'Avec réforme',
            color: COLORS.reform,
            points: current.points.map((p) => ({ x: p.year, y: p.income })),
            stopYear: Number.isFinite(last) ? last + 1 : null,
          },
        ]),
    {
      id: 'reference',
      label: 'Sans réforme',
      color: COLORS.reference,
      dash: '6 4',
      points: current.points.map((p) => ({ x: p.year, y: p.income_ref })),
    },
  ]
  return (
    <>
      <p>
        Des ménages inventés, mais courants. Choisissez celui qui vous ressemble le plus.
        {!isReference && year <= last && ` À droite de chaque ménage : l'écart en ${year}, avec et sans réforme.`}
        {band !== casesBand &&
          ` Ces exemples sont calculés avec la fourchette ${BAND_LABELS[casesBand]}, quel que soit votre choix plus haut.`}
      </p>
      {year > last && (
        <p className="hh-warning">
          Avec {isReference ? 'les règles actuelles' : 'ce paquet'}, la dette est restructurée vers {last + 1} : il
          n&apos;y a pas de chiffre pour {year}.
        </p>
      )}
      <div className="hh-cases">
        <fieldset className="hh-case-list">
          <legend className="visually-hidden">Ménage type</legend>
          {list.map((c) => (
            <label key={c.id} className={c.id === current.id ? 'is-chosen' : ''}>
              <input
                type="radio"
                name="menage-type"
                value={c.id}
                checked={c.id === current.id}
                onChange={() => setChosen(c.id)}
              />
              <span>
                {c.label}
                <small className="hh-level">{c.description}</small>
              </span>
              {!isReference && year <= last && <strong>{pct(change(at(c)))}</strong>}
            </label>
          ))}
        </fieldset>
        <div>
          {now && !isReference && (
            <p className="hh-lead">
              En {year} : <strong>{eur(now.income)}</strong> par an avec réforme, au lieu de {eur(now.income_ref)}.
              Écart : <strong>{eurChange(now.income - now.income_ref)}</strong> par an ({pct(change(now))}).
            </p>
          )}
          <LineChart
            title={`${current.label} : revenu disponible du ménage`}
            unit="€"
            digits={0}
            format={eur}
            series={series}
            year={year}
            markers
            minSpan={0.08 * Math.max(...current.points.map((p) => p.income_ref))}
            note="Euros de 2026 par an. Années calculées : les points."
          />
        </div>
      </div>
      {!isReference && year <= last && (
        <DataTable
          summary="Voir tous les ménages types"
          caption={`Revenu disponible des ménages types en ${year}, euros par an`}
          rows={list}
          columns={[
            { label: 'Ménage', value: (c) => c.label },
            { label: 'Sans réforme', value: (c) => eur(at(c)?.income_ref) },
            { label: 'Avec réforme', value: (c) => eur(at(c)?.income) },
            { label: 'Écart', value: (c) => eurChange(at(c)?.income - at(c)?.income_ref) },
            { label: 'Écart en %', value: (c) => pct(change(at(c))) },
          ]}
        />
      )}
      <p className="muted-note">
        Revenus après impôts, taxe foncière comprise. La prime de Noël et les aides locales ne sont pas comptées. Une
        personne qui part plus tard à la retraite gagne un revenu, mais perd du temps libre : cette perte n&apos;est pas
        comptée.
      </p>
      {refStop && refStop <= 2056 && !isReference && (
        <p className="muted-note">
          Sans réforme, la dette serait restructurée vers {refStop}. Les revenus « sans réforme » ne comptent pas les
          pertes que cela causerait.
        </p>
      )}
    </>
  )
}
