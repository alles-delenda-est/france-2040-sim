import React from 'react'
import DocLink from './DocLink.jsx'
import { crisisYears, fmtDebt } from '../format.js'

const LABELS = {
  officiel: 'Officielle (PLF 2027, plan du gouvernement)',
  commission: 'Commission européenne (à politique inchangée)',
}

const fmt = (v, digits = 1) => {
  if (typeof v !== 'number' || !Number.isFinite(v)) return '—'
  // Avoid printing "-0,0" for tiny negative values
  const n = Math.abs(v) < 0.5 * 10 ** -digits ? 0 : v
  return n.toLocaleString('fr-FR', { minimumFractionDigits: digits, maximumFractionDigits: digits })
}

function yearRow(path, year) {
  return path?.years?.find((r) => r.year === year)
}

export default function ReferenceWarning({ referencePaths, referenceDefault, scenario }) {
  if (!referencePaths) return null
  const variants = Object.keys(referencePaths)
  const floorByRef = scenario?.prudent_floor_by_reference

  return (
    <section className="reference-warning" role="note" aria-labelledby="reference-warning-title">
      <h2 id="reference-warning-title">
        ⚠ Trajectoire de référence : les prévisions officielles sont trop optimistes depuis des
        années
      </h2>
      <p>
        Chaque paquet est mesuré par rapport à une trajectoire « sans réforme ». Ce simulateur
        utilise par défaut la <strong>trajectoire de la Commission européenne à politique
        inchangée</strong> (déficit 5,5 % en 2026, 5,4 % en 2027, 5,7 % en 2028). Le chiffre de 2027
        compte déjà des mesures du projet de budget, mais aucune autre économie n&apos;est supposée ensuite. La <strong>trajectoire officielle</strong> du
        gouvernement (PLF 2027 : 5,4 % en 2026 → 2,8 % en 2029) n&apos;est montrée qu&apos;à titre
        de comparaison : c&apos;est un <strong>plan</strong>, qui suppose environ 3 points de PIB de
        mesures non encore votées, et aucune trajectoire officielle n&apos;existe après 2029.
      </p>
      <ul>
        <li>
          La loi de programmation 2023-2027 visait un déficit de 4,4 % du PIB en 2024 et 3,7 % en
          2025 : résultats 5,8 % et 5,1 % (Insee).
        </li>
        <li>
          La date du retour sous 3 % de déficit est passée de 2013 à 2027, puis à 2029.
        </li>
        <li>
          La cible de dette de fin de loi de programmation a toujours été dépassée : de 15 points
          de PIB (2017), 5 points (2019) et 20 points (2022, Covid et crise énergétique compris)
          (Haut Conseil des finances publiques, note d&apos;étude 2025-1).
        </li>
        <li>
          Le déficit 2026 prévu à 5,0 % dans la loi de finances est déjà réestimé à 5,4 %.
        </li>
      </ul>
      <p>
        <strong>Pourquoi ce choix :</strong> mesuré contre le plan officiel, un paquet paraîtrait
        plus solvable qu&apos;il ne l&apos;est, car l&apos;effort supposé par le plan
        s&apos;ajouterait au sien. Le tableau ci-dessous montre l&apos;écart.
      </p>

      <div className="table-scroll">
        <table className="reference-table">
          <caption>
            En % du PIB · toutes les colonnes : scénario très pessimiste, sans gain de l&apos;IA
          </caption>
          <thead>
            <tr>
              <th scope="col">Trajectoire de référence</th>
              <th scope="col">Déficit 2029, sans réforme</th>
              <th scope="col">Dette 2040, sans réforme</th>
              <th scope="col">Restructuration forcée, sans réforme</th>
              {floorByRef && <th scope="col">Dette 2040, {scenario.label}</th>}
              {floorByRef && <th scope="col">Restructuration forcée, {scenario.label}</th>}
            </tr>
          </thead>
          <tbody>
            {variants.map((v) => {
              const ref29 = yearRow(referencePaths[v], 2029)
              const ref40 = yearRow(referencePaths[v], 2040)
              const sc40 = floorByRef ? yearRow(floorByRef[v], 2040) : null
              return (
                <tr key={v}>
                  <th scope="row">
                    {LABELS[v] || v}
                    {v === referenceDefault ? ' — par défaut' : ''}
                  </th>
                  <td>{fmt(ref29 && -ref29.balance_pct_gdp)}</td>
                  <td>{fmtDebt(ref40, referencePaths[v], 0)}</td>
                  <td>{crisisYears(referencePaths[v])}</td>
                  {floorByRef && <td>{fmtDebt(sc40, floorByRef[v], 0)}</td>}
                  {floorByRef && <td>{crisisYears(floorByRef[v])}</td>}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <p className="muted-note">
        Après les derniers chiffres publiés (2029 pour la trajectoire officielle, 2028 pour la
        Commission), ces trajectoires sont des extrapolations du modèle, pas des projections
        publiées. Par honnêteté : depuis la création du HCFP (2013), les prévisions à
        un an sont à peu près sans biais, et le déficit 2025 a été inférieur de 0,3 point à la
        prévision ; l&apos;optimisme se concentre dans les objectifs pluriannuels. Sources :{' '}
        <DocLink file="REFERENCE_PATH.md" />.
      </p>
    </section>
  )
}
