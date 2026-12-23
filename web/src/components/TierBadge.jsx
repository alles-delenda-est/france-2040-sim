import React from 'react'

const TIER_META = {
  1: {
    short: 'T1',
    label: 'T1 · Chiffrage statutaire (barème)',
    cls: 'tier-badge tier-1',
    title:
      'Chiffrage statutaire direct (barème DGFiP/DSS ou moteur policyengine-fr), hors élasticités macroéconomiques.',
  },
  2: {
    short: 'T2',
    label: 'T2 · Canal macro (effet estimé)',
    cls: 'tier-badge tier-2',
    title:
      'Effet sur la croissance ou l’emploi. Valeur basse, centrale et haute dans le catalogue des paramètres, avec leur source ; quatre d’entre elles (allègements, logement, énergie, immigration) sont des hypothèses.',
  },
  3: {
    short: 'T3',
    label: "T3 · Trajectoire d'économies supposée",
    cls: 'tier-badge tier-3',
    title: 'Hypothèse normative de dépense publique sans modèle micro-administratif sous-jacent.',
  },
}

export default function TierBadge({ tier, secondaryTier = null, isFinancingOnly = false }) {
  const meta = TIER_META[tier] || TIER_META[2]
  const secMeta = secondaryTier ? TIER_META[secondaryTier] : null

  return (
    <span className="tier-badge-group">
      <span className={meta.cls} title={meta.title}>
        {meta.label}
      </span>
      {secMeta && (
        <span className="tier-secondary" title={secMeta.title}>
          + {secMeta.short}
        </span>
      )}
      {isFinancingOnly && (
        <span
          className="tier-badge tier-financing"
          title="Financement SEC 2010 uniquement : réduit la dette brute de transition, jamais le déficit public Maastricht."
        >
          Financement SEC 2010 uniquement
        </span>
      )}
    </span>
  )
}
