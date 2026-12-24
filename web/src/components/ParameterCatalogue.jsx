import React, { useState } from 'react'

const CATEGORY_LABELS = {
  static_yield: 'Rendements statutaires (T1)',
  pensions: 'Retraites & âge légal',
  behavioural: 'Érosions comportementales',
  tier3: 'Économies supposées (T3)',
  growth: 'Effets des réformes sur la croissance',
  jobs: "Effets des impôts sur le travail sur l'emploi",
  epistemic_bands: 'Scénario très pessimiste',
  sovereign_risk: 'Prime de risque souveraine',
  ai_capture: "Captation des gains de l'IA",
  land_tax: 'Foncier & rente (LVT)',
  household_incidence: 'Incidence ménages',
}

const fmtVal = (v) =>
  typeof v === 'number'
    ? v.toLocaleString('fr-FR', { maximumFractionDigits: 3 })
    : '—'

export default function ParameterCatalogue({ parameters }) {
  const [statusFilter, setStatusFilter] = useState('all')
  if (!Array.isArray(parameters) || parameters.length === 0) return null

  const filtered = parameters.filter((p) =>
    statusFilter === 'all' ? true : p.epistemic_status === statusFilter,
  )

  return (
    <section className="panel-card">
      <details>
        <summary className="param-summary">
          <span>
            Catalogue unique des paramètres ({parameters.length} entrées ·{' '}
            {parameters.filter((p) => p.epistemic_status === 'sourced').length} sourcés ·{' '}
            {parameters.filter((p) => p.epistemic_status === 'assumption').length} hypothèses)
          </span>
        </summary>

        <div className="section-header-row" style={{ marginTop: 12 }}>
          <p className="muted-note">
            Aligné sur <code>budget_fr_sim_test</code> (<code>src/engine/params.js</code>) et{' '}
            <code>CapiModel</code>. Chaque paramètre indique explicitement s&apos;il est{' '}
            <strong>sourcé</strong> ou une <strong>hypothèse</strong>, avec bornes plausibles.
          </p>
          <div className="filter-pills" role="group" aria-label="Filtrer par statut épistémique">
            {[
              { id: 'all', label: `Tous (${parameters.length})` },
              {
                id: 'sourced',
                label: `Sourcés (${parameters.filter((p) => p.epistemic_status === 'sourced').length})`,
              },
              {
                id: 'assumption',
                label: `Hypothèses (${parameters.filter((p) => p.epistemic_status === 'assumption').length})`,
              },
            ].map((b) => (
              <button
                key={b.id}
                type="button"
                className={`pill-btn ${statusFilter === b.id ? 'active' : ''}`}
                onClick={() => setStatusFilter(b.id)}
              >
                {b.label}
              </button>
            ))}
          </div>
        </div>

        <div className="table-scroll">
          <table className="incidence-table param-table">
            <thead>
              <tr>
                <th>Paramètre</th>
                <th>Catégorie</th>
                <th>Valeur</th>
                <th>Statut</th>
                <th>Bornes</th>
                <th>Source &amp; notes</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((p) => (
                <tr key={p.id}>
                  <td>
                    <strong>{p.label}</strong>
                    <div className="muted-note" style={{ fontSize: 11 }}>
                      <code>{p.id}</code>
                    </div>
                  </td>
                  <td>{CATEGORY_LABELS[p.category] || p.category}</td>
                  <td>
                    <strong>
                      {fmtVal(p.value)} <small>{p.unit}</small>
                    </strong>
                  </td>
                  <td>
                    <span className={`status-pill ${p.epistemic_status}`}>
                      {p.epistemic_status === 'sourced' ? 'Sourcé' : 'Hypothèse'}
                    </span>
                  </td>
                  <td>
                    {Array.isArray(p.bounds)
                      ? `[${fmtVal(p.bounds[0])} ; ${fmtVal(p.bounds[1])}]`
                      : '—'}
                  </td>
                  <td>
                    <div>{p.source}</div>
                    {p.notes && (
                      <div className="muted-note" style={{ fontSize: 11 }}>
                        {p.notes}
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  )
}
