import React, { useEffect, useState } from 'react'
import LeverCatalog from './components/LeverCatalog.jsx'
import ScenarioCharts from './components/ScenarioCharts.jsx'
import ReferenceWarning from './components/ReferenceWarning.jsx'

export default function App() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [presetId, setPresetId] = useState('paquet_complet_2040')
  const [band, setBand] = useState('central')
  const [transitionFin, setTransitionFin] = useState('deficit')

  useEffect(() => {
    fetch('./data/atlas-export.json')
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then(setData)
      .catch((err) => setError(err.message))
  }, [])

  if (error) {
    return (
      <main className="app-shell">
        <div className="panel-card error-card">
          <h1>Erreur de chargement</h1>
          <p>Impossible de charger atlas-export.json : {error}</p>
        </div>
      </main>
    )
  }

  if (!data) {
    return (
      <main className="app-shell">
        <div className="panel-card">Chargement de l&apos;Atlas France 2040…</div>
      </main>
    )
  }

  const scenarioList = Object.values(data.scenarios)
  const baseScenario = data.scenarios[presetId] || scenarioList[0]
  // Funded-pension transition: borrowing (default) or tax financing, when the package has one
  const finOptions = baseScenario.transition_financing?.options
  const altResults = finOptions && transitionFin !== 'deficit' ? finOptions[transitionFin] : null
  // Household microsimulation is run for the borrowing case only; keep it on display
  const activeScenario = altResults
    ? {
        ...baseScenario,
        ...altResults,
        bands: {
          ...altResults.bands,
          central: {
            ...altResults.bands.central,
            microsim: baseScenario.bands.central?.microsim ?? null,
          },
        },
      }
    : baseScenario

  // Size of the transition tax at its start (2027), read from the exported results
  const taxRows = finOptions?.tva?.prudent_ai_zero_floor?.apu_rows
  const baseRows = baseScenario.prudent_ai_zero_floor?.apu_rows
  const tax2027Pct =
    taxRows && baseRows && taxRows[1] && baseRows[1]
      ? (100 * (taxRows[1].financement_md - baseRows[1].financement_md)) / taxRows[1].gdp_md
      : null
  const statuQuo = data.scenarios.statu_quo

  return (
    <main className="app-shell">
      <div className="prealpha-banner" role="alert">
        <strong>Version pré-alpha — résultats non valides.</strong> Une revue du
        17 décembre 2026 a relevé des défauts qui déterminent les résultats principaux
        (effet de demande de signe inversé, transition des retraites absente de la
        trajectoire de dette). Ne citez ni ne publiez aucun chiffre de ce simulateur
        avant leur correction.
      </div>
      <ReferenceWarning
        referencePaths={data.reference_paths}
        referenceDefault={data.reference_default}
        scenario={activeScenario}
      />
      <header className="hero-header">
        <div>
          <span className="eyebrow">Atlas de campagne France 2040 · Simulateur micro-macro unifié</span>
          <h1>France 2040 — Architecture budgétaire, foncière, retraites &amp; IA × Travail</h1>
          <p className="muted-note">
            Panel stratifié de <strong>{data.panel_meta.n_sample.toLocaleString('fr-FR')}</strong>{' '}
            ménages (DEFF Kish {data.panel_meta.kish_deff} · n_eff ≈{' '}
            {data.panel_meta.n_eff.toLocaleString('fr-FR')}) · Moteur statutaire{' '}
            <code>policyengine-fr</code>{' '}
            <strong>{data.panel_meta.policyengine_fr_active ? 'actif' : 'inactif'}</strong> ·
            Boucle APU 3 blocs E1–E12 + queue retraites CapiModel 2057–2075.
          </p>
        </div>

        <div className="control-bar">
          <div className="control-group">
            <label htmlFor="preset-select">Paquet de politiques publiques</label>
            <select
              id="preset-select"
              value={activeScenario.id}
              onChange={(e) => {
                setPresetId(e.target.value)
                setTransitionFin('deficit')
              }}
            >
              {scenarioList.map((sc) => (
                <option key={sc.id} value={sc.id}>
                  {sc.label}
                </option>
              ))}
            </select>
          </div>

          {finOptions && (
            <div className="control-group">
              <span id="transition-fin-label">Financement de la transition vers la capitalisation</span>
              <div className="filter-pills" role="group" aria-labelledby="transition-fin-label">
                {[
                  { id: 'deficit', label: 'Emprunt (dette)' },
                  { id: 'tva', label: 'Impôt (TVA ou CSG)' },
                ].map((o) => (
                  <button
                    key={o.id}
                    type="button"
                    className={`pill-btn ${transitionFin === o.id ? 'active' : ''}`}
                    onClick={() => setTransitionFin(o.id)}
                    aria-pressed={transitionFin === o.id}
                  >
                    {o.label}
                  </button>
                ))}
              </div>
              <small className="muted-note">
                {tax2027Pct !== null
                  ? `Impôt : environ ${tax2027Pct.toLocaleString('fr-FR', { maximumFractionDigits: 1 })} % du PIB en 2027, puis décroissant`
                  : 'Impôt : décroissant'}{' '}
                à mesure que les prélèvements sur les fonds de capitalisation montent en charge. TVA et CSG ont le même effet macroéconomique dans cette version.
                L&apos;incidence par ménage affichée correspond au financement par emprunt.
              </small>
            </div>
          )}

          <div className="control-group">
            <span id="band-label">Fourchette d&apos;incertitude (élasticités + IA)</span>
            <div className="filter-pills" role="group" aria-labelledby="band-label">
              {[
                { id: 'prudent', label: 'Prudent' },
                { id: 'central', label: 'Central' },
                { id: 'ambitieux', label: 'Ambitieux' },
              ].map((b) => (
                <button
                  key={b.id}
                  type="button"
                  className={`pill-btn ${band === b.id ? 'active' : ''}`}
                  onClick={() => setBand(b.id)}
                  aria-pressed={band === b.id}
                >
                  {b.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </header>

      <div className="scenario-tagline">
        <strong>{activeScenario.label} :</strong> {activeScenario.tagline}
      </div>

      <ScenarioCharts scenario={activeScenario} statuQuo={statuQuo} band={band} />

      <LeverCatalog
        levers={data.levers}
        scenarioLevers={activeScenario.levers}
        scenarioFinancement={activeScenario.financement}
      />
    </main>
  )
}
