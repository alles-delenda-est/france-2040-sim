// « Les ménages jusqu'en 2056 »: reads dynamic.json by itself, so that the rest of the Atlas works
// when the file is missing, broken or does not hold the chosen package.

import { useState } from 'react'
import { BAND_LABELS, fmt } from '../../format.js'
import AfterRent from './AfterRent.jsx'
import CasesPanel from './CasesPanel.jsx'
import EvolutionPanel from './EvolutionPanel.jsx'
import DataSection, { Message, PackageSelect, Part } from './Frame.jsx'
import IncomePanel from './IncomePanel.jsx'
import KeyPoints from './KeyPoints.jsx'
import PackageWords, { list } from './PackageWords.jsx'
import PopulationPanel from './PopulationPanel.jsx'
import WinnersPanel from './WinnersPanel.jsx'
import { DYNAMIC, lastValidYear, useDataFile } from './data.js'
import './households.css'

const DEFAULT_YEAR = 2040

const INCOME_WORDS = {
  niveau_de_vie: 'Niveau de vie : revenu disponible après TVA, rapporté à la taille du ménage',
  menage: 'Revenu disponible du ménage, après TVA',
}

const drawsText = (draws) =>
  draws > 1
    ? `Chiffres : moyenne de ${draws} calculs, chacun avec sa population simulée.`
    : 'Un seul calcul pour le moment : les chiffres peuvent encore bouger un peu.'

function Results({ data, atlas, presetId, onPreset, band, onBand, ai, fixedAge, transitionFin }) {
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
  const ignored = [
    ai && 'elle ne compte pas les gains de l’IA',
    fixedAge && 'l’âge de la retraite y suit l’espérance de vie',
    transitionFin !== 'deficit' && 'elle suppose que la transition des retraites est financée par l’emprunt',
  ].filter(Boolean)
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
        <PackageSelect scenarios={scenarios} value={presetId} onChange={onPreset} />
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

      <PackageWords atlas={atlas} />

      {ignored.length > 0 && !isReference && (
        <p className="hh-note">Cette partie ne suit pas tous vos réglages : {list(ignored)}.</p>
      )}
      {result && !isReference && (
        <KeyPoints presetId={presetId} band={band} result={result} year={year} refStop={refStop} run={run} />
      )}

      <Part id="hh-income" title="1. Ce que cela change pour les gens">
        {result ? (
          <IncomePanel
            draws={meta.draws}
            levers={atlas?.levers}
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
        {result && (
          <AfterRent
            result={result}
            today={run.households?.['2026']}
            year={year}
            lastSoundYear={refStop ? refStop - 1 : null}
          />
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

      <Part folded id="hh-evolution" title="3. Comment le pays évolue">
        <EvolutionPanel
          scenario={scenario}
          run={run}
          reference={reference}
          year={year}
          isReference={isReference}
          households={meta.households}
          draws={meta.draws}
        />
      </Part>

      <Part id="hh-winners" title={isReference ? '4. Pauvreté et inégalités' : '4. Qui gagne, qui perd'}>
        {result ? (
          <WinnersPanel
            draws={meta.draws}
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
        <Part folded id="hh-population" title="5. Qui vit en France d'ici 2056">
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
        {new Date(`${meta.built}T12:00:00`).toLocaleDateString('fr-FR', { dateStyle: 'long' })}. {drawsText(meta.draws)}{' '}
        Les tableaux et graphiques plus bas sur la dette et le déficit utilisent encore l&apos;ancien calcul.
      </p>
    </>
  )
}

export default function HouseholdsSection(props) {
  return (
    <DataSection
      id="menages-2056"
      title="Les ménages jusqu'en 2056"
      file={useDataFile(...DYNAMIC)}
      choice={`${props.presetId} ${props.band}`}
    >
      {(data) => <Results data={data} {...props} />}
    </DataSection>
  )
}
