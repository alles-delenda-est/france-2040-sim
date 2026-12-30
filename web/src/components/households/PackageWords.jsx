// What the chosen package does, in a few plain words. Written from the levers of the package
// (web/public/data/atlas-export.json, from presets.py): nothing to update here when a value changes.
// tests/test_dynamic_web_file.py checks that no lever of a package is left out.

import { fmt } from '../../format.js'

const points = (v) => `${fmt(v, Number.isInteger(v) ? 0 : 1)}\u00a0point${Math.abs(v) >= 2 ? 's' : ''}`
const age = (v) => `${Math.floor(v)} ans${v % 1 ? ' et demi' : ''}`
export const list = (items) =>
  items.length > 1 ? `${items.slice(0, -1).join(', ')} et ${items[items.length - 1]}` : items[0]

/** Public services on which a package saves. */
export const savingsOn = (levers) =>
  [
    levers.dep_admin_millesfeuille > 0 && 'l’administration',
    levers.ondam < 0 && 'la santé',
    ...(levers.dep_regalien_education < 0 ? ['l’éducation', 'la défense', 'la sécurité'] : []),
  ].filter(Boolean)

/** Taxes that the land tax replaces, by scenario (1: S1, 2 and 3: S2, 4 and 5: S3; 3 and 5 with the wealth tax). */
export const replacedByLandTax = (code) => {
  const scenario = Math.round(code)
  return [
    'de la taxe foncière',
    [3, 5].includes(scenario) && 'de l’impôt sur la fortune immobilière',
    scenario >= 2 && 'de l’impôt sur les plus-values immobilières',
    scenario >= 4 && 'de l’impôt sur les loyers',
    'des taxes à l’achat d’un logement',
  ].filter(Boolean)
}

function words({ levers, bands, legal_age: legalAge }) {
  const central = bands.central
  // Total rise, with the part that pays for the new relief on low wages
  const vat = Math.round(10 * (central.vat_points ?? levers.tva_normal ?? 0)) / 10
  const landExtra = central.lvt_incremental?.net_yield_md ?? 0
  const savings = savingsOn(levers)
  const asks = [
    vat > 0 && `TVA +${points(vat)}`,
    levers.csg_activite_delta > 0 && `CSG +${points(levers.csg_activite_delta)}`,
    levers.age_legal && `retraite à ${age(levers.age_legal)}`,
    // The households are always computed with this rule, whatever the switch of the page
    legalAge && 'un âge de la retraite qui suit l’espérance de vie',
    levers.indexation_pensions < 0 && 'pensions moins revalorisées',
    levers.pension_mode > 0 && 'pensions élevées réduites',
    levers.ir_bareme_delta > 0 && `impôt sur le revenu +${fmt(levers.ir_bareme_delta, 0)}\u00a0%`,
    levers.ir_abattement_pensions > 0 && 'fin de l’abattement d’impôt des retraités',
    levers.travail_assurance_chomage < 0 && 'chômage moins généreux',
    landExtra > 0 && `taxe sur le sol (${fmt(landExtra, 0)}\u00a0Md€ de plus que les impôts qu’elle remplace)`,
    levers.lvt_scenario > 0 && !(landExtra > 0) && 'taxe sur le sol (autant que les impôts qu’elle remplace)',
    savings.length > 0 && `économies sur ${list(savings)}`,
  ].filter(Boolean)
  const gives = [
    (levers.cotis_patronales_delta < 0 || levers.smic_rgdu_slope > 0) && 'moins de cotisations pour les employeurs',
    levers.is_impots_prod < 0 && 'moins d’impôts pour les entreprises',
    levers.ir_bareme_delta < 0 && `impôt sur le revenu ${fmt(levers.ir_bareme_delta, 0)}\u00a0%`,
    levers.lvt_scenario > 0 && `fin ${list(replacedByLandTax(levers.lvt_scenario))}`,
    (levers.af_deplafonnement > 0 || levers.ir_plafond_qf > 1) &&
      'aides aux familles',
  ].filter(Boolean)
  const rules = [
    levers.logement_offre_plu > 0 && 'construire',
    levers.travail_licenciement > 0 && 'licencier',
    levers.energie_deregulation > 0 && 'produire de l’énergie',
    levers.services_concurrence > 0 && 'ouvrir des commerces et exercer des professions réglementées',
  ].filter(Boolean)
  return { asks, gives, rules, levers }
}

export default function PackageWords({ atlas }) {
  if (!atlas?.bands?.central) return null
  const { asks, gives, rules, levers } = words(atlas)
  if (asks.length + gives.length === 0) return <p>Ce choix n&apos;ajoute aucune mesure : les règles actuelles continuent.</p>
  const others = [
    rules.length > 0 && `règles assouplies pour ${list(rules)}`,
    levers.immigration_selection > 0 && 'immigration davantage choisie selon la qualification',
    levers.emploi_jeunes > 0 && 'aide au travail des moins de 25 ans',
    levers.pension_mode === 3 &&
      'une partie des cotisations retraite versée sur des comptes d’épargne individuels, et un emprunt pour payer les pensions en attendant',
    levers.hlm_cdc_transition > 0 && 'vente de logements sociaux',
  ].filter(Boolean)
  return (
    <ul className="hh-package">
      <li>
        <strong>Ce paquet demande :</strong> {asks.join(', ')}.
      </li>
      {gives.length > 0 && (
        <li>
          <strong>En échange :</strong> {gives.join(', ')}.
        </li>
      )}
      {others.length > 0 && (
        <li>
          <strong>Et aussi :</strong> {others.join(' ; ')}.
        </li>
      )}
    </ul>
  )
}
