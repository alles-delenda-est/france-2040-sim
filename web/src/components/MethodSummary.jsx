import React from 'react'
import DocLink from './DocLink.jsx'
import decisions from '../decisions.json'
import { crisisText } from '../format.js'

const FULL_DOC = 'METHODOLOGIE.md'

const fmtDate = (iso) =>
  new Date(`${iso}T12:00:00`).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })

// "il ne la stabilise pas (restructuration forcée vers 2054)"
const outcome = (r) => {
  const crisis = crisisText(r)
  return `il ${r.is_solvent_2056 ? 'la stabilise' : 'ne la stabilise pas'}${crisis ? ` (${crisis})` : ''}`
}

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
              inchangée. Son chiffre de 2027 compte déjà des mesures du projet de budget.
            </li>
            <li>
              <strong>Budget :</strong> les mesures fiscales sont chiffrées par un rendement publié (1 point de
              TVA = 7,5 Md€) ; les économies de dépenses sont supposées. Le tout est suivi année par année, avec
              les effets sur la croissance et les intérêts.
            </li>
            <li>
              <strong>Ménages :</strong> un panel de ménages fictifs, calé sur les statistiques publiques, montre qui
              paie. Dans « Les ménages jusqu&apos;en 2056 », ils vieillissent d&apos;année en année et leurs impôts reviennent
              dans les comptes publics. Les autres parties gardent l&apos;ancien calcul, sans ce retour.
            </li>
            <li>
              <strong>Test sévère :</strong> chaque résultat est aussi donné dans un « scénario très pessimiste » :
              ni gains de l&apos;IA ni gains de croissance, coût des hausses de TVA et de CSG au plus haut, et la moitié
              des économies supposées.
            </li>
          </ul>
        </div>
        <div>
          <h3>À savoir avant de citer un chiffre</h3>
          <ul>
            {floor && stress && (
              <li>
                Avec les hypothèses centrales, « {flagship.label} »{' '}
                {flagship.bands?.central?.is_solvent_2056 ? 'stabilise' : 'ne stabilise pas'} la dette, à condition que
                toutes les économies prévues soient faites et qu&apos;il n&apos;y ait aucune récession (
                <a href="#et-si">sinon ?</a>). Dans le scénario
                très pessimiste, {outcome(floor)} si la moitié des économies supposées se réalise, et{' '}
                {outcome(stress)} si aucune ne se réalise.
              </li>
            )}
            <li>
              Les effets des réformes sur la croissance restent incertains. Ceux du logement, de l&apos;énergie et
              de l&apos;immigration sont surtout des hypothèses. La taxe sur le sol est supposée ne pas freiner la
              croissance.
            </li>
            <li>
              L&apos;ancien tableau par décile surestime les pertes dues à l&apos;âge légal : il compte les pensions non
              versées, mais pas les salaires gagnés en travaillant plus longtemps. Avec Équinoxe 2025, le neuvième
              dixième (D9) perd un peu plus que le dernier (D10) en proportion du revenu, mais bien moins en euros. L&apos;ordre
              en proportion dépend de la source retenue. La
              revalorisation des pensions et prestations après une hausse de TVA y est comptée en année pleine, alors
              qu&apos;elle arrive avec un an de retard. Les aides au logement et l&apos;allocation aux adultes
              handicapés, absentes du panel, n&apos;y figurent pas.
            </li>
            <li>
              Les gains de l&apos;IA ne sont comptés que si vous le demandez. Leur ampleur est une hypothèse, comme{' '}
              {assumptions} des {catalogue.length} paramètres du catalogue. La part qu&apos;en obtient la France est calculée
              à partir d&apos;un graphique de l&apos;OCDE.
            </li>
            <li>
              Le modèle suppose que les prêteurs s&apos;arrêtent à partir d&apos;un certain niveau de dette ou de taux. Ces
              seuils sont des choix : les dates de crise sont des ordres de grandeur. Les résultats ne comptent pas ce que la crise
              ferait à l&apos;économie : voir <a href="#sans-reforme">Et sans réforme ?</a>
            </li>
          </ul>
        </div>
      </div>

      <details>
        <summary className="param-summary">Les {decisions.length} choix de modélisation et leurs raisons</summary>
        <p className="muted-note">
          Quand un choix dit qu&apos;un paquet « stabilise la dette », c&apos;est dans le calcul central : toutes les
          économies prévues sont faites et il n&apos;y a aucune récession.
        </p>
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
