import React, { useState } from 'react'
import TierBadge from './TierBadge.jsx'

const FAMILY_LABELS = {
  family_demography: 'A. Famille & Démographie',
  tax_land_capital: 'B. Fiscalité, Sol & Capital',
  labour_wedge_market: 'C. Travail & Coin socio-fiscal',
  pensions_capitalisation: 'D. Retraites & Capitalisation',
  housing_mobility: 'E. Logement & Mobilité',
  public_spending_growth: 'F. Dépenses publiques & Croissance',
  immigration: 'G. Immigration',
}

const FINANCEMENT_LABELS = {
  deficit: 'Déficit',
  tva: 'Financé TVA',
  csg: 'Financé CSG',
  lvt_incremental: 'Financé LVT incrémentale',
  depenses: 'Financé Dépenses (#20–#22)',
}

export default function LeverCatalog({ levers, scenarioLevers, scenarioFinancement }) {
  const [tierFilter, setTierFilter] = useState('all')

  const filteredLevers = levers.filter((lv) =>
    tierFilter === 'all' ? true : lv.tier === Number(tierFilter),
  )

  const families = Object.keys(FAMILY_LABELS)

  return (
    <section className="panel-card">
      <div className="section-header-row">
        <div>
          <h2>Catalogue des 26 leviers — Classification épistémique en 3 niveaux</h2>
          <p className="muted-note">
            Chaque curseur affiche explicitement son niveau épistémique principal :{' '}
            <strong>T1</strong> (chiffrage statutaire / <code>policyengine-fr</code>),{' '}
            <strong>T2</strong> (canal macro à élasticité sourcée),{' '}
            <strong>T3</strong> (trajectoire d&apos;économies supposée).
          </p>
        </div>
        <div className="filter-pills" role="group" aria-label="Filtrer par niveau">
          {[
            { id: 'all', label: `Tous (${levers.length})` },
            { id: '1', label: `T1 (${levers.filter((l) => l.tier === 1).length})` },
            { id: '2', label: `T2 (${levers.filter((l) => l.tier === 2).length})` },
            { id: '3', label: `T3 (${levers.filter((l) => l.tier === 3).length})` },
          ].map((btn) => (
            <button
              key={btn.id}
              type="button"
              className={`pill-btn ${tierFilter === btn.id ? 'active' : ''}`}
              onClick={() => setTierFilter(btn.id)}
            >
              {btn.label}
            </button>
          ))}
        </div>
      </div>

      {families.map((famKey) => {
        const items = filteredLevers.filter((lv) => lv.family === famKey)
        if (items.length === 0) return null
        return (
          <div key={famKey} className="lever-family-group">
            <h3>{FAMILY_LABELS[famKey]}</h3>
            <div className="lever-grid">
              {items.map((lv) => {
                const activeVal =
                  scenarioLevers[lv.id] !== undefined ? scenarioLevers[lv.id] : lv.default
                const fundMode = scenarioFinancement?.[lv.id]
                const isModified = activeVal !== lv.default

                return (
                  <div key={lv.id} className={`lever-card ${isModified ? 'lever-active' : ''}`}>
                    <div className="lever-top-row">
                      <span className="lever-title">
                        <strong>#{lv.num}</strong> {lv.label}
                      </span>
                      <span className="lever-value-chip">
                        {activeVal} <small>{lv.unit}</small>
                      </span>
                    </div>

                    <div className="lever-slider-row">
                      <input
                        type="range"
                        min={lv.min_val}
                        max={lv.max_val}
                        step={lv.step}
                        value={activeVal}
                        readOnly
                        aria-label={`#${lv.num} ${lv.label} (${lv.tier_badge})`}
                      />
                      <div className="slider-meta-row">
                        <span className="range-bounds">
                          [{lv.min_val} .. {lv.max_val}]
                        </span>
                        <TierBadge
                          tier={lv.tier}
                          secondaryTier={lv.secondary_tier}
                          isFinancingOnly={lv.is_financing_only}
                        />
                      </div>
                    </div>

                    {lv.supports_financement && (
                      <div className="financement-line">
                        <span>Règle de financement :</span>{' '}
                        <span className={`fin-pill ${fundMode ? 'fin-set' : ''}`}>
                          {fundMode ? FINANCEMENT_LABELS[fundMode] || fundMode : 'Neutre / par défaut'}
                        </span>
                      </div>
                    )}

                    <p className="lever-summary">{lv.summary}</p>
                    <p className="lever-citation">Sources : {lv.citation}</p>
                  </div>
                )
              })}
            </div>
          </div>
        )
      })}
    </section>
  )
}
