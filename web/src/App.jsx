import React, { useEffect, useState } from 'react'
import LeverCatalog from './components/LeverCatalog.jsx'
import ScenarioCharts from './components/ScenarioCharts.jsx'
import TransitionTaxPanel from './components/TransitionTaxPanel.jsx'
import RiskPremiumPanel from './components/RiskPremiumPanel.jsx'
import AiCapturePanel from './components/AiCapturePanel.jsx'
import CorporateEffectPanel from './components/CorporateEffectPanel.jsx'
import ReferenceWarning from './components/ReferenceWarning.jsx'
import MethodSummary from './components/MethodSummary.jsx'
import ParameterCatalogue from './components/ParameterCatalogue.jsx'
import HorizonPanel from './components/HorizonPanel.jsx'
import OtherSimulators from './components/OtherSimulators.jsx'
import HouseholdsSection from './components/households/HouseholdsSection.jsx'
import { fmtAge } from './format.js'
import WhatIfSection from './components/households/WhatIfSection.jsx'
import WithoutReformSection from './components/households/WithoutReformSection.jsx'

export default function App() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [presetId, setPresetId] = useState('paquet_complet_2040')
  const [band, setBand] = useState('central')
  const [transitionFin, setTransitionFin] = useState('deficit')
  // Productivity gains from AI: too uncertain to be counted unless the reader asks for them
  const [ai, setAi] = useState(false)

  // Legal age following life expectancy: in every reform, unless the reader switches it off
  const [indexed, setIndexed] = useState(true)

  const choosePreset = (id) => {
    setPresetId(id)
    setTransitionFin('deficit')
  }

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

  const withAi = (r) => (ai ? { ...r, bands: r.bands_with_ai } : r)
  const scenarioList = Object.values(data.scenarios)
  const listed = data.scenarios[presetId] || scenarioList[0]
  // A fixed legal age was computed with borrowing only: no choice of financing then
  const fixedAge = !indexed && listed.without_age_indexation
  const baseScenario = fixedAge ? { ...listed, ...fixedAge, transition_financing: null } : listed
  // Funded-pension transition: borrowing (default) or tax financing, when the package has one
  const finOptions = baseScenario.transition_financing?.options
  const altResults = finOptions && transitionFin !== 'deficit' ? finOptions[transitionFin] : null
  // Household microsimulation is run for the borrowing case only; keep it on display
  // (and without AI gains, which it does not use)
  const chosen = withAi({ ...baseScenario, ...altResults })
  const activeScenario = {
    ...chosen,
    bands: {
      ...chosen.bands,
      central: {
        ...chosen.bands.central,
        microsim: listed.bands.central?.microsim ?? null,
      },
    },
  }

  // The transition tax (rate, burden by decile) for the selected band, when a tax is chosen
  const transitionTax = (altResults && activeScenario.bands[band]?.transition_tax) ?? null
  const statuQuo = withAi(data.scenarios.statu_quo)

  return (
    <main className="app-shell">
      <ReferenceWarning
        referencePaths={data.reference_paths}
        referenceDefault={data.reference_default}
        scenario={activeScenario}
      />
      <header className="hero-header">
        <div>
          <span className="eyebrow">Atlas France 2040 · Simulateur micro-macro unifié</span>
          <h1>France 2040 — Architecture budgétaire, foncière, retraites &amp; IA × Travail</h1>
          <p className="muted-note">
            Panel stratifié de <strong>{data.panel_meta.n_sample.toLocaleString('fr-FR')}</strong>{' '}
            ménages (DEFF Kish {data.panel_meta.kish_deff} · n_eff ≈{' '}
            {data.panel_meta.n_eff.toLocaleString('fr-FR')}) · Moteur statutaire{' '}
            <code>policyengine-fr</code>{' '}
            <strong>{data.panel_meta.policyengine_fr_active ? 'actif' : 'inactif'}</strong> ·
            Boucle APU 3 blocs E1–E12 + queue retraites CapiModel 2057–2075.
          </p>
          <p>
            <a href="#menages-2056">Les ménages jusqu&apos;en 2056</a> ·{' '}
            <a href="#sans-reforme">Et sans réforme ?</a> ·{' '}
            <a href="#et-si">Et si tout ne se passe pas comme prévu ?</a> ·{' '}
            <a href="#methode">Méthode et principaux choix</a>
          </p>
        </div>

        <div className="control-bar">
          <div className="control-group">
            <label htmlFor="preset-select">Paquet de politiques publiques</label>
            <select
              id="preset-select"
              value={activeScenario.id}
              onChange={(e) => choosePreset(e.target.value)}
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
                  { id: 'tva', label: 'Hausse du taux normal de TVA' },
                  { id: 'tva_assiette', label: 'Fin des taux réduits de TVA' },
                  { id: 'csg', label: 'Hausse de CSG' },
                ]
                  .filter((o) => o.id === 'deficit' || finOptions[o.id])
                  .map((o) => (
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
                Emprunt : la dette de transition est remboursée par les prélèvements sur les fonds de
                capitalisation. Hausse du taux normal ou de la CSG : pas de dette de transition, mais une
                hausse de taux qui culmine au départ. Fin des taux réduits : rendement plafonné, le reste
                est emprunté. L&apos;incidence policyengine-fr affichée plus bas correspond au
                financement par emprunt.
              </small>
              <TransitionTaxPanel tax={transitionTax} bandLabel={band} />
            </div>
          )}

          <div className="control-group">
            <span id="band-label">Fourchette d&apos;incertitude (croissance{ai && ' + IA'})</span>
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
            <small className="muted-note">
              Prudent : bas de fourchette pour ce que les réformes rapportent en croissance, haut de
              fourchette pour ce que les hausses d&apos;impôt coûtent. Ambitieux : l&apos;inverse. Un scénario
              très pessimiste est toujours affiché à côté.
            </small>
          </div>

          {listed.legal_age && (
            <div className="control-group">
              <span id="age-index-label">Âge de la retraite et espérance de vie</span>
              <div className="filter-pills" role="group" aria-labelledby="age-index-label">
                {[
                  { on: true, label: 'Âge indexé' },
                  { on: false, label: 'Âge fixe' },
                ].map((o) => (
                  <button
                    key={o.label}
                    type="button"
                    className={`pill-btn ${indexed === o.on ? 'active' : ''}`}
                    onClick={() => {
                      setIndexed(o.on)
                      setTransitionFin('deficit')
                    }}
                    aria-pressed={indexed === o.on}
                  >
                    {o.label}
                  </button>
                ))}
              </div>
              <small className="muted-note">
                Dans toutes les réformes, l&apos;âge légal suit ensuite l&apos;espérance de vie : quand elle gagne un an,
                il recule de huit mois. Avec ce paquet : {fmtAge(listed.legal_age.fixed)} pour les personnes nées en
                1969, puis {fmtAge(listed.legal_age.indexed['2040'])} en 2040 et{' '}
                {fmtAge(listed.legal_age.indexed['2056'])} en 2056. « Âge fixe » arrête cette hausse. Sans réforme,
                l&apos;âge reste à 64 ans.
              </small>
            </div>
          )}

          <div className="control-group">
            <span id="ai-label">Gains de productivité de l&apos;IA</span>
            <div className="filter-pills" role="group" aria-labelledby="ai-label">
              {[
                { on: false, label: 'Non comptés' },
                { on: true, label: 'Comptés' },
              ].map((o) => (
                <button
                  key={o.label}
                  type="button"
                  className={`pill-btn ${ai === o.on ? 'active' : ''}`}
                  onClick={() => setAi(o.on)}
                  aria-pressed={ai === o.on}
                >
                  {o.label}
                </button>
              ))}
            </div>
            <small className="muted-note">
              Ces gains sont très incertains. Par défaut, ils ne sont comptés ni sans réforme ni avec les
              réformes. « Comptés » les ajoute des deux côtés.
            </small>
          </div>
        </div>
      </header>

      <div className="scenario-tagline">
        <strong>{activeScenario.label} :</strong> {activeScenario.tagline}
      </div>

      <HorizonPanel
        result={activeScenario.bands[band]}
        reference={statuQuo?.bands[band]}
        band={band}
        isReference={activeScenario.id === 'statu_quo'}
      />

      <HouseholdsSection
        atlas={baseScenario}
        presetId={activeScenario.id}
        onPreset={choosePreset}
        band={band}
        onBand={setBand}
        ai={ai}
        fixedAge={Boolean(fixedAge)}
        transitionFin={transitionFin}
      />

      <WithoutReformSection scenarios={scenarioList} presetId={activeScenario.id} />

      <WhatIfSection scenarios={scenarioList} presetId={activeScenario.id} onPreset={choosePreset} />

      <ScenarioCharts
        scenario={activeScenario}
        statuQuo={statuQuo}
        band={band}
        ai={ai}
      />

      {fixedAge && (
        <p className="muted-note">
          Les tableaux de sensibilité ci-dessous et le tableau par niveau de vie gardent l&apos;âge indexé, la règle
          par défaut.
          {listed.transition_financing &&
            ' L’âge fixe n’est calculé qu’avec une transition des retraites financée par l’emprunt.'}
        </p>
      )}

      <RiskPremiumPanel
        premiums={baseScenario.risk_premium_sensitivity?.[band]}
        baseRates={baseScenario.base_rate_sensitivity?.[band]}
        baseRatePct={data.base_rate_pct}
        limits={data.restructuring_limits}
        band={band}
        presets={data.risk_premium_presets}
        defaultPreset={data.risk_premium_default}
        debtMaxPct={data.risk_premium_empirical_debt_max_pct}
      />

      {ai && (
        <AiCapturePanel
          sensitivity={baseScenario.ai_capture_sensitivity?.[band]}
          band={band}
          labels={data.ai_capture_labels}
          defaultOption={data.ai_capture_default}
        />
      )}

      <CorporateEffectPanel
        sensitivity={baseScenario.corporate_effect_sensitivity?.[band]}
        band={band}
        labels={data.corporate_effect_labels}
        defaultOption={data.corporate_effect_default?.[band]}
        parameter={data.parameters?.find((p) => p.id === 'growth_corporate')}
        buildUp={data.parameters?.find((p) => p.id === 'corporate_build_up')}
      />

      <MethodSummary parameters={data.parameters} flagship={data.scenarios.paquet_complet_2040} />

      <LeverCatalog
        levers={data.levers}
        scenarioLevers={activeScenario.levers}
        scenarioFinancement={activeScenario.financement}
      />

      <ParameterCatalogue parameters={data.parameters} />

      <OtherSimulators />
    </main>
  )
}
