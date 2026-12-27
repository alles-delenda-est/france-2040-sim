// « Les ménages jusqu'en 2056 »: reads dynamic.json by itself, so that the rest of the Atlas works
// when the file is missing, broken or does not hold the chosen package.

import { Component, useEffect, useState } from 'react'
import { BAND_LABELS, fmt } from '../../format.js'
import CasesPanel from './CasesPanel.jsx'
import EvolutionPanel from './EvolutionPanel.jsx'
import IncomePanel from './IncomePanel.jsx'
import PopulationPanel from './PopulationPanel.jsx'
import WinnersPanel from './WinnersPanel.jsx'
import { lastValidYear, loadDynamic } from './data.js'
import './households.css'

const DEFAULT_YEAR = 2040

const INCOME_WORDS = {
  niveau_de_vie: 'Niveau de vie : revenu disponible après TVA, rapporté à la taille du ménage',
  menage: 'Revenu disponible du ménage, après TVA',
}

class Guard extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  // Another package may be complete: try again
  componentDidUpdate(previous) {
    if (this.state.failed && previous.choice !== this.props.choice) this.setState({ failed: false })
  }

  componentDidCatch(error) {
    console.error('Les ménages jusqu’en 2056 :', error)
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <Frame>
        <Message>Ces résultats ne peuvent pas être affichés : le fichier est incomplet.</Message>
      </Frame>
    )
  }
}

const Message = ({ children }) => (
  <p className="hh-warning" role="status">
    {children} Le reste de l&apos;Atlas fonctionne normalement.
  </p>
)

const Frame = ({ children }) => (
  <section id="menages-2056" className="households" aria-labelledby="households-title">
    <h2 id="households-title">Les ménages jusqu&apos;en 2056</h2>
    {children}
  </section>
)

const Part = ({ id, title, children }) => (
  <section className="panel-card hh-part" aria-labelledby={id}>
    <h3 id={id}>{title}</h3>
    {children}
  </section>
)

function Results({ data, presetId, onPreset, band, onBand, ai, transitionFin }) {
  const { meta } = data
  const scenarios = Object.entries(data.scenarios).map(([id, s]) => ({ ...s, id }))
  const statuQuo = data.scenarios.statu_quo
  // The base year comes before any reform: nothing to compare
  const years = meta.eval_years.filter((y) => y > 2026)
  const [year, setYear] = useState(years.includes(DEFAULT_YEAR) ? DEFAULT_YEAR : years[0])

  const scenario = scenarios.find((s) => s.id === presetId)
  const run = scenario?.bands?.[band]
  if (!run)
    return <Message>Ce paquet n&apos;a pas encore été calculé avec les ménages, pour cette fourchette.</Message>

  const isReference = scenario.id === 'statu_quo'
  const reference = statuQuo?.bands?.[band]
  const last = lastValidYear(run)
  const result = year <= last ? run.households?.[year] : null
  const refStop = reference && !isReference ? lastValidYear(reference) + 1 : Infinity
  const noResult = (
    <p className="hh-warning">
      {year > last
        ? `${isReference ? 'Sans réforme' : 'Avec ce paquet'}, la dette est restructurée vers ${last + 1} : il n'y a pas de chiffre pour ${year}. Choisissez une année plus proche.`
        : `Pas de résultat pour ${year}.`}
    </p>
  )

  return (
    <>
      <p className="muted-note">
        {fmt(meta.households, 0)} ménages simulés vieillissent année après année, avec leurs salaires, leurs
        retraites, leurs impôts et leurs aides. Aucun n&apos;est un ménage réel. Tous les montants sont en euros de
        2026. « Sans réforme » veut dire la même France, la même année, avec les règles actuelles.
      </p>

      <div className="hh-controls" role="group" aria-label="Réglages des ménages jusqu'en 2056">
        <label className="hh-select-package">
          <span>Paquet</span>
          <select value={presetId} onChange={(e) => onPreset(e.target.value)}>
            {scenarios.map((s) => (
              <option key={s.id} value={s.id}>
                {s.label}
              </option>
            ))}
          </select>
        </label>
        <label className="hh-select-band">
          <span>Fourchette</span>
          <select value={band} onChange={(e) => onBand(e.target.value)}>
            {Object.keys(scenario.bands).map((b) => (
              <option key={b} value={b}>
                {BAND_LABELS[b] ?? b}
              </option>
            ))}
          </select>
        </label>
        <div className="hh-years" role="group" aria-label="Année">
          {years.map((y) => (
            <button
              key={y}
              type="button"
              className={`pill-btn ${y === year ? 'active' : ''}`}
              aria-pressed={y === year}
              onClick={() => setYear(y)}
            >
              {y}
            </button>
          ))}
        </div>
      </div>

      {(ai || transitionFin !== 'deficit') && !isReference && (
        <p className="hh-note">
          Cette partie ne suit pas tous vos réglages :
          {ai && ' elle ne compte pas les gains de l’IA'}
          {ai && transitionFin !== 'deficit' && ' et'}
          {transitionFin !== 'deficit' && ' elle suppose que la transition des retraites est financée par l’emprunt'}.
        </p>
      )}
      {year >= refStop && (
        <p className="hh-warning">
          <strong>Comparaison fragile en {year}.</strong> Sans réforme, la dette serait restructurée vers {refStop}. La
          France « sans réforme » de {year} ne compte pas les pertes que cela causerait.
        </p>
      )}

      <Part id="hh-income" title="1. Ce que cela change pour les gens">
        {result ? (
          <IncomePanel
            scenario={scenario}
            result={result}
            year={year}
            isReference={isReference}
            studentNote={meta.note_students}
            incomeWords={INCOME_WORDS[meta.income_unit] ?? INCOME_WORDS.niveau_de_vie}
          />
        ) : (
          noResult
        )}
      </Part>

      <Part id="hh-cases" title="2. Et quelqu'un comme moi ?">
        <CasesPanel
          cases={data.cases}
          scenario={scenario}
          statuQuo={statuQuo}
          casesBand={meta.cases_band ?? 'central'}
          band={band}
          year={year}
          isReference={isReference}
        />
      </Part>

      <Part id="hh-evolution" title="3. Comment le pays évolue">
        <EvolutionPanel
          scenario={scenario}
          run={run}
          reference={reference}
          year={year}
          isReference={isReference}
          households={meta.households}
        />
      </Part>

      <Part id="hh-winners" title={isReference ? '4. Pauvreté et inégalités' : '4. Qui gagne, qui perd'}>
        {result ? (
          <WinnersPanel
            scenario={scenario}
            run={run}
            result={result}
            year={year}
            isReference={isReference}
            studentNote={meta.note_students}
          />
        ) : (
          noResult
        )}
      </Part>

      {data.population?.length > 1 && (
        <Part id="hh-population" title="5. Qui vit en France d'ici 2056">
          <PopulationPanel population={data.population} year={year} />
        </Part>
      )}

      {meta.limits?.length > 0 && (
        <Part id="hh-limits" title="6. Ce que ce calcul ne sait pas faire">
          <ul className="hh-limits">
            {meta.limits.map((text) => (
              <li key={text}>{text}</li>
            ))}
          </ul>
        </Part>
      )}
      <p className="muted-note">
        Règles d&apos;impôts et d&apos;aides : loi de {meta.law_year}. Calcul du{' '}
        {new Date(`${meta.built}T12:00:00`).toLocaleDateString('fr-FR', { dateStyle: 'long' })}. Les autres
        tableaux de l&apos;Atlas utilisent l&apos;ancien calcul : leurs chiffres peuvent être différents.
      </p>
    </>
  )
}

export default function HouseholdsSection(props) {
  const [state, setState] = useState({ status: 'loading' })
  useEffect(() => {
    let current = true
    loadDynamic()
      .catch((error) => {
        console.error('dynamic.json :', error)
        return { status: 'error' }
      })
      .then((next) => current && setState(next))
    return () => {
      current = false
    }
  }, [])

  if (state.status === 'ready')
    return (
      <Guard choice={`${props.presetId} ${props.band}`}>
        <Frame>
          <Results data={state.data} {...props} />
        </Frame>
      </Guard>
    )
  return (
    <Frame>
      {state.status === 'loading' && <p className="muted-note">Chargement des ménages…</p>}
      {state.status === 'absent' && (
        <Message>Ces résultats ne sont pas encore publiés : le calcul par ménage n&apos;est pas disponible.</Message>
      )}
      {state.status === 'error' && <Message>Ces résultats n&apos;ont pas pu être lus.</Message>}
    </Frame>
  )
}
