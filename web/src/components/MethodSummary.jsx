import React from 'react'
import DocLink from './DocLink.jsx'
import decisions from '../decisions.json'

const FULL_DOC = 'METHODOLOGIE.md'

const fmtDate = (iso) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })

/** Short version of docs/METHODOLOGIE.md. Decisions come from decisions.json, shared with that document. */
export default function MethodSummary({ parameters, flagship }) {
  const catalogue = parameters ?? []
  const assumptions = catalogue.filter((p) => p.epistemic_status === 'assumption').length
  const floor = flagship?.prudent_ai_zero_floor
  const stress = flagship?.prudent_ai_zero_tier3_zero_stress

  return (
    <section className="panel-card method-summary" id="methode">
      <h2>Méthode et principaux choix</h2>
      <p>
        L&apos;Atlas compare chaque paquet de réformes à une France sans réforme, jusqu&apos;en 2056. Ce
        n&apos;est pas une prévision : les écarts entre paquets sont plus fiables que les niveaux.{' '}
        <DocLink file={FULL_DOC}>Lire la méthodologie complète</DocLink>
      </p>

      <div className="method-columns">
        <div>
          <h3>Comment le calcul fonctionne</h3>
          <ul>
            <li>
              <strong>Point de comparaison :</strong> la prévision de la Commission européenne à politique
              inchangée, sans économie non votée.
            </li>
            <li>
              <strong>Budget :</strong> les mesures fiscales sont chiffrées par un rendement publié (1 point de
              TVA = 7,5 Md€) ; les économies de dépenses sont supposées. Le tout est suivi année par année, avec
              les effets sur la croissance et les intérêts.
            </li>
            <li>
              <strong>Ménages :</strong> un panel de ménages fictifs, calé sur les statistiques publiques, montre qui
              paie. Il n&apos;alimente pas les comptes publics.
            </li>
            <li>
              <strong>Prudence :</strong> chaque résultat est aussi donné dans un « plancher prudent » : sans IA,
              sans effet des réformes sur la croissance et avec la moitié des économies supposées.
            </li>
          </ul>
        </div>
        <div>
          <h3>À savoir avant de citer un chiffre</h3>
          <ul>
            {floor && stress && (
              <li>
                Dans le plancher prudent, « {flagship.label} »{' '}
                {floor.is_solvent_2056 ? 'stabilise' : 'ne stabilise pas'} la dette. Dans ce même plancher, sans aucune
                des économies supposées, il {stress.is_solvent_2056 ? 'la stabilise' : 'ne la stabilise pas'}.
              </li>
            )}
            <li>
              Les effets des réformes sur la croissance sont le point le moins documenté : leurs valeurs sont
              fixées par le modèle, et les hausses de TVA et de CSG des paquets n&apos;y freinent pas la croissance.
            </li>
            <li>
              Le tableau des ménages ne compte ni les réductions de pensions d&apos;Équinoxe ni le recul de
              l&apos;âge légal : il sous-estime les pertes des retraités aux pensions élevées.
            </li>
            <li>
              Les gains de l&apos;IA et la part qu&apos;en capte la France sont des hypothèses, comme{' '}
              {assumptions} des {catalogue.length} paramètres du catalogue.
            </li>
            <li>Le modèle ne simule pas de crise financière : les taux montent progressivement avec la dette.</li>
          </ul>
        </div>
      </div>

      <details>
        <summary className="param-summary">Les {decisions.length} choix de modélisation et leurs raisons</summary>
        <ul className="decision-list">
          {decisions.map((d) => (
            <li key={`${d.date}-${d.sujet}`}>
              <strong>{d.sujet}</strong> <span className="muted-note">({fmtDate(d.date)})</span>
              <p>{d.choix}</p>
              <p className="muted-note">
                Pourquoi : {d.raison} <DocLink file={d.doc}>Détail</DocLink>
              </p>
            </li>
          ))}
        </ul>
      </details>
    </section>
  )
}
