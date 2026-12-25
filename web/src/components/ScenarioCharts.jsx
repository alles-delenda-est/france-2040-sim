import React, { useState } from 'react'
import { BAND_LABELS, fmt } from '../format.js'

function SvgTrajectoryChart({ title, unit, seriesList, refLineY = null }) {
  const width = 560
  const height = 220
  const padL = 46
  const padR = 16
  const padT = 16
  const padB = 28

  const allVals = seriesList.flatMap((s) => s.points.map((p) => p.y))
  if (refLineY !== null) allVals.push(refLineY)
  const minY = Math.floor(Math.min(...allVals) - 2)
  const maxY = Math.ceil(Math.max(...allVals) + 2)
  const years = seriesList[0]?.points.map((p) => p.x) || []
  const minX = years[0] || 2026
  const maxX = years[years.length - 1] || 2056

  const toX = (x) =>
    padL + ((x - minX) / Math.max(maxX - minX, 1)) * (width - padL - padR)
  const toY = (y) =>
    height - padB - ((y - minY) / Math.max(maxY - minY, 1e-6)) * (height - padT - padB)

  const ticksY = 4
  const yLabels = Array.from({ length: ticksY + 1 }, (_, i) => {
    const val = minY + ((maxY - minY) * i) / ticksY
    return { val, py: toY(val) }
  })

  return (
    <div className="chart-box">
      <div className="chart-header">
        <h4>{title}</h4>
        <span className="muted-note">{unit}</span>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="chart-svg" role="img" aria-label={title}>
        {yLabels.map((t, i) => (
          <g key={i}>
            <line
              x1={padL}
              y1={t.py}
              x2={width - padR}
              y2={t.py}
              stroke="#334155"
              strokeDasharray="3 3"
              strokeWidth="1"
            />
            <text x={padL - 6} y={t.py + 4} textAnchor="end" className="axis-label">
              {t.val.toFixed(0)}
            </text>
          </g>
        ))}

        {refLineY !== null && (
          <g>
            <line
              x1={padL}
              y1={toY(refLineY)}
              x2={width - padR}
              y2={toY(refLineY)}
              stroke="#f43f5e"
              strokeDasharray="5 4"
              strokeWidth="1.5"
            />
            <text
              x={width - padR - 4}
              y={toY(refLineY) - 4}
              textAnchor="end"
              className="ref-label"
            >
              Maastricht {refLineY.toFixed(1)} %
            </text>
          </g>
        )}

        {[2026, 2032, 2040, 2048, 2056].map((yr) => (
          <text key={yr} x={toX(yr)} y={height - 8} textAnchor="middle" className="axis-label">
            {yr}
          </text>
        ))}

        {seriesList.map((s) => {
          const d = s.points
            .map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${toX(p.x).toFixed(1)} ${toY(p.y).toFixed(1)}`)
            .join(' ')
          return (
            <path
              key={s.label}
              d={d}
              fill="none"
              stroke={s.color}
              strokeWidth={s.width || 2.5}
              strokeDasharray={s.dash || undefined}
            />
          )
        })}
      </svg>
      <div className="chart-legend">
        {seriesList.map((s) => (
          <span key={s.label} className="legend-item">
            <span className="legend-swatch" style={{ backgroundColor: s.color }} />
            {s.label}
          </span>
        ))}
      </div>
    </div>
  )
}

const CHANNEL_LABELS = {
  labour_wedge: 'Coin socio-fiscal & activation',
  age_legal_participation: 'Âge légal & participation',
  housing_plu_mobility: 'Logement / PLU / ZAN & mobilité',
  corporate_capital_is: "Coût du capital & IS / impôts de prod.",
  energy_industrial: 'Énergie post-ARENH & permis',
  immigration_mix: 'Mix qualification immigration hors UE',
  household_taxes: 'TVA, CSG & impôt sur le revenu (coût des hausses et des financements)',
  labour_tax_jobs: "Emplois créés ou perdus par les impôts sur le travail",
  transition_tax: 'Impôt finançant la transition des retraites (coût)',
  ai_tfp_level: 'PTF IA × Travail (Φ borné, transitoire)',
  cyclical_demand: 'Effet demande conjoncturel résiduel',
}

// Household table formatting (older exports lack the component fields: show a dash).
function fmtEur(v) {
  if (v === undefined || v === null || Number.isNaN(v)) return '—'
  const r = Math.round(v)
  return `${r > 0 ? '+' : ''}${r === 0 ? 0 : r}\u00a0€`
}
function fmtPct(v) {
  if (v === undefined || v === null || Number.isNaN(v)) return '—'
  const clean = Math.abs(v) < 0.005 ? 0 : v
  return `${clean.toFixed(2)}\u00a0%`
}
function fmtMd(meur, signed = false) {
  if (meur === undefined || meur === null || Number.isNaN(meur)) return '—'
  const md = meur / 1000
  const clean = Math.abs(md) < 0.05 ? 0 : md
  return `${signed && clean > 0 ? '+' : ''}${clean.toFixed(1)} Md€`
}
function fmtPts(v) {
  if (v === undefined || v === null || Number.isNaN(v)) return '—'
  return `${v >= 0 ? '+' : ''}${v.toFixed(2)} pt`
}

export default function ScenarioCharts({
  scenario,
  statuQuo,
  band,
}) {
  // Reader's choice of wage pass-through for the long-run view (null = the central value).
  const [passThrough, setPassThrough] = useState(null)
  const headline = scenario.bands[band]
  const ms = scenario.bands.central?.microsim
  const ptCentral = ms?.wage_pass_through ?? 0.5
  const ptOptions = ms?.wage_pass_through_options || []
  const hasFullWage = typeof ms?.r_wage_full_meur === 'number'
  const hasEmployerCut = hasFullWage && ms.r_wage_full_meur !== 0
  const pt = hasEmployerCut && passThrough !== null ? passThrough : ptCentral
  const ptLabel = `${Math.round(100 * pt)} %`
  const wageOf = (row) =>
    hasFullWage ? pt * row.eur_yr_salaires_plein : row.eur_yr_salaires_lt
  const pctLongRunOf = (row) =>
    hasFullWage ? row.pct_ndv + pt * row.pct_salaires_plein : row.pct_ndv_long_terme
  const wageTotalMeur = hasFullWage ? pt * ms.r_wage_full_meur : ms?.r_wage_pass_through_meur
  const floor = scenario.prudent_ai_zero_floor
  const stress = scenario.prudent_ai_zero_tier3_zero_stress || null
  const sqHeadline = statuQuo.bands[band]
  const sqFloor = statuQuo.prudent_ai_zero_floor

  const getYearRow = (res, yr) => res.apu_rows.find((r) => r.year === yr) || res.apu_rows[0]
  const h2040 = getYearRow(headline, 2040)
  const h2056 = getYearRow(headline, 2056)
  const f2040 = getYearRow(floor, 2040)
  const f2056 = getYearRow(floor, 2056)
  const s2040 = stress ? getYearRow(stress, 2040) : null
  const s2056 = stress ? getYearRow(stress, 2056) : null

  const debtSeries = [
    {
      label: `Scénario (bande ${BAND_LABELS[band] ?? band}, IA active)`,
      color: '#2dd4bf',
      points: headline.apu_rows.map((r) => ({ x: r.year, y: r.debt_pct_gdp })),
    },
    {
      label: 'Scénario très pessimiste',
      color: '#f59e0b',
      dash: '6 4',
      points: floor.apu_rows.map((r) => ({ x: r.year, y: r.debt_pct_gdp })),
    },
    ...(stress
      ? [
          {
            label: 'Très pessimiste, sans aucune économie',
            color: '#c084fc',
            dash: '4 3',
            points: stress.apu_rows.map((r) => ({ x: r.year, y: r.debt_pct_gdp })),
          },
        ]
      : []),
    {
      label: `Statu quo (bande ${BAND_LABELS[band] ?? band}, IA active)`,
      color: '#94a3b8',
      width: 1.6,
      dash: '3 3',
      points: sqHeadline.apu_rows.map((r) => ({ x: r.year, y: r.debt_pct_gdp })),
    },
    {
      label: 'Statu quo sans IA — à comparer au scénario très pessimiste',
      color: '#f87171',
      width: 1.6,
      dash: '2 4',
      points: sqFloor.apu_rows.map((r) => ({ x: r.year, y: r.debt_pct_gdp })),
    },
  ]

  const balanceSeries = [
    {
      label: `Scénario (bande ${BAND_LABELS[band] ?? band}, IA active)`,
      color: '#2dd4bf',
      points: headline.apu_rows.map((r) => ({ x: r.year, y: r.maastricht_balance_pct_gdp })),
    },
    {
      label: 'Scénario très pessimiste',
      color: '#f59e0b',
      dash: '6 4',
      points: floor.apu_rows.map((r) => ({ x: r.year, y: r.maastricht_balance_pct_gdp })),
    },
    ...(stress
      ? [
          {
            label: 'Très pessimiste, sans aucune économie',
            color: '#c084fc',
            dash: '4 3',
            points: stress.apu_rows.map((r) => ({ x: r.year, y: r.maastricht_balance_pct_gdp })),
          },
        ]
      : []),
    {
      label: `Statu quo (bande ${BAND_LABELS[band] ?? band}, IA active)`,
      color: '#94a3b8',
      width: 1.6,
      dash: '3 3',
      points: sqHeadline.apu_rows.map((r) => ({ x: r.year, y: r.maastricht_balance_pct_gdp })),
    },
    {
      label: 'Statu quo sans IA — à comparer au scénario très pessimiste',
      color: '#f87171',
      width: 1.6,
      dash: '2 4',
      points: sqFloor.apu_rows.map((r) => ({ x: r.year, y: r.maastricht_balance_pct_gdp })),
    },
  ]

  const microsim = scenario.bands.central?.microsim

  // Low and high ends of each growth effect: the prudent and ambitious bands
  const channelRange = (k) => {
    const [lo, hi] = ['prudent', 'ambitieux'].map((b) => scenario.bands[b]?.gdp_channels_2040_pct?.[k])
    if (k === 'cyclical_demand' || !Number.isFinite(lo) || !Number.isFinite(hi) || lo === hi) return null
    return (
      <small className="muted-note">
        {' '}
        ({fmt(lo, 2)} à {fmt(hi, 2)})
      </small>
    )
  }

  return (
    <div className="scenario-dashboard">
      <small className="muted-note">
        « Dette stabilisée » : déficit public ≤ 3 % du PIB en 2056 et dette de 2056 pas plus élevée
        que celle de 2051 (+0,5 point). C&apos;est un critère de stabilisation en fin d&apos;horizon, pas
        une preuve de soutenabilité à long terme. <strong>Scénario très pessimiste</strong> : aucun
        gain de l&apos;IA, aucun gain de croissance grâce aux réformes, mais le coût des hausses
        de TVA, de CSG et d&apos;impôt sur le revenu compté au plus haut, aucun bénéfice ramené par une baisse de l&apos;impôt sur les sociétés, et la
        moitié seulement des économies de dépenses supposées.
        Ces mauvaises surprises sont peu probables toutes ensemble : c&apos;est un test, pas une
        prévision prudente.
      </small>
      <div className="comparison-banner">
        <div className="kpi-card kpi-headline">
          <div className="kpi-badge-row">
            <span className="pill-tag">
              Bande {BAND_LABELS[band] ?? band} · IA activée
            </span>
            <span className={`solvency-pill ${headline.is_solvent_2056 ? 'ok' : 'ko'}`} title="Critère : déficit public ≤ 3 % du PIB en 2056 et dette 2056 ≤ dette 2051 + 0,5 point. Ce n'est pas un test de soutenabilité à long terme.">
              {headline.is_solvent_2056 ? 'Dette stabilisée en 2056' : 'Dette non stabilisée en 2056'}
            </span>
          </div>
          <div className="kpi-metrics">
            <div>
              <small>Solde 2040 / 2056</small>
              <strong>
                {h2040.maastricht_balance_pct_gdp.toFixed(2)} % /{' '}
                {h2056.maastricht_balance_pct_gdp.toFixed(2)} % PIB
              </strong>
            </div>
            <div>
              <small>Dette 2040 / 2056</small>
              <strong>
                {h2040.debt_pct_gdp.toFixed(1)} % / {h2056.debt_pct_gdp.toFixed(1)} % PIB
              </strong>
            </div>
            <div>
              <small>Écart PIB 2040</small>
              <strong>
                {headline.gdp_channels_2040_pct.total_vs_ref_pct >= 0 ? '+' : ''}
                {headline.gdp_channels_2040_pct.total_vs_ref_pct.toFixed(2)} % (
                {headline.gdp_channels_2040_pct.gdp_gain_md_eur.toFixed(0)} Md€)
              </strong>
            </div>
          </div>
        </div>

        <div className="kpi-card kpi-floor">
          <div className="kpi-badge-row">
            <span className="pill-tag pill-amber">
              Scénario très pessimiste
            </span>
            <span className={`solvency-pill ${floor.is_solvent_2056 ? 'ok' : 'ko'}`} title="Critère : déficit public ≤ 3 % du PIB en 2056 et dette 2056 ≤ dette 2051 + 0,5 point. Ce n'est pas un test de soutenabilité à long terme.">
              {floor.is_solvent_2056 ? 'Dette stabilisée en 2056' : 'Dette non stabilisée en 2056'}
            </span>
          </div>
          <div className="kpi-metrics">
            <div>
              <small>Solde 2040 / 2056</small>
              <strong>
                {f2040.maastricht_balance_pct_gdp.toFixed(2)} % /{' '}
                {f2056.maastricht_balance_pct_gdp.toFixed(2)} % PIB
              </strong>
            </div>
            <div>
              <small>Dette 2040 / 2056</small>
              <strong>
                {f2040.debt_pct_gdp.toFixed(1)} % / {f2056.debt_pct_gdp.toFixed(1)} % PIB
              </strong>
            </div>
            <div>
              <small>3 blocs APU 2040 (Md€)</small>
              <strong>
                État {f2040.central_balance_md.toFixed(0)} · ASSO {f2040.asso_balance_md.toFixed(0)} · APUL{' '}
                {f2040.local_balance_md.toFixed(0)}
              </strong>
            </div>
          </div>
        </div>

        {stress && s2040 && s2056 && (
          <div className="kpi-card kpi-stress">
            <div className="kpi-badge-row">
              <span className="pill-tag pill-purple">
                Très pessimiste, sans aucune économie
              </span>
              <span className={`solvency-pill ${stress.is_solvent_2056 ? 'ok' : 'ko'}`} title="Critère : déficit public ≤ 3 % du PIB en 2056 et dette 2056 ≤ dette 2051 + 0,5 point. Ce n'est pas un test de soutenabilité à long terme.">
                {stress.is_solvent_2056 ? 'Dette stabilisée en 2056' : 'Dette non stabilisée en 2056'}
              </span>
            </div>
            <div className="kpi-metrics">
              <div>
                <small>Solde 2040 / 2056</small>
                <strong>
                  {s2040.maastricht_balance_pct_gdp.toFixed(2)} % /{' '}
                  {s2056.maastricht_balance_pct_gdp.toFixed(2)} % PIB
                </strong>
              </div>
              <div>
                <small>Dette 2040 / 2056</small>
                <strong>
                  {s2040.debt_pct_gdp.toFixed(1)} % / {s2056.debt_pct_gdp.toFixed(1)} % PIB
                </strong>
              </div>
              <div>
                <small>T3 comptées (Md€ 2026)</small>
                <strong>
                  {stress.tier_breakdown_2040_md.tier3_assumed_savings_md.toFixed(1)} Md€
                </strong>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="charts-grid">
        <SvgTrajectoryChart
          title="Trajectoire de dette publique APU (2026–2056)"
          unit="% PIB"
          seriesList={debtSeries}
        />
        <SvgTrajectoryChart
          title="Solde public Maastricht (2026–2056)"
          unit="% PIB"
          seriesList={balanceSeries}
          refLineY={-3.0}
        />
      </div>

      <div className="details-grid">
        <div className="panel-card">
          <h3>Piliers épistémiques (2040, Md€ 2026) &amp; LVT / Loyers</h3>
          <div className="tier-bars">
            <div className="tier-bar-row">
              <span>T1 · Chiffrage statutaire (+ financement)</span>
              <strong>{headline.tier_breakdown_2040_md.tier1_statutory_md.toFixed(1)} Md€</strong>
            </div>
            <div className="tier-bar-row">
              <span>T2 · Canal macro &amp; stabilisateurs (net vs réf.)</span>
              <strong>{headline.tier_breakdown_2040_md.tier2_macro_md.toFixed(1)} Md€</strong>
            </div>
            <div className="tier-bar-row">
              <span>
                T3 · Économies supposées (#20–#22) · scénario très pessimiste :{' '}
                {floor.tier_breakdown_2040_md.tier3_assumed_savings_md.toFixed(1)} Md€ (la moitié)
              </span>
              <strong>{headline.tier_breakdown_2040_md.tier3_assumed_savings_md.toFixed(1)} Md€</strong>
            </div>
          </div>

          <div className="subbox">
            <h4>LVT incrémentale post-capitalisation &amp; absorption loyers</h4>
            <p className="muted-note">
              Rendement net : <strong>{headline.lvt_incremental.net_yield_md.toFixed(2)} Md€</strong> ·
              Taux incrémental exact :{' '}
              <strong>{(headline.lvt_incremental.tau_inc * 1000).toFixed(2)} ‰</strong> · ΔV/V₀ :{' '}
              <strong>{(headline.lvt_incremental.delta_v_ratio * 100).toFixed(2)} %</strong> · Base
              foncière post-cap :{' '}
              <strong>{headline.lvt_incremental.post_cap_land_base_md.toFixed(0)} Md€</strong>.
            </p>
            {headline.lvt_incremental.ceiling_hit && (
              <p className="lvt-shortfall-warning" role="alert">
                <strong>Plafond de rente foncière atteint :</strong> rendement demandé{' '}
                {headline.lvt_incremental.requested_yield_md.toFixed(2)} Md€, rendement maximal
                collectable {headline.lvt_incremental.net_yield_md.toFixed(2)} Md€ —{' '}
                <strong>
                  déficit non couvert de {headline.lvt_incremental.shortfall_md.toFixed(2)} Md€
                </strong>{' '}
                maintenu en déficit public.
              </p>
            )}
            <p className="muted-note">
              Absorption loyers zone tendue (2030, couplée au levier #17 PLU/ZAN) :{' '}
              <strong>{headline.rent_absorption_2030_tight_pct.toFixed(2)} %</strong>.
            </p>
          </div>
        </div>

        <div className="panel-card">
          <h3>Décomposition euro-pour-euro PIB 2040 &amp; Queue retraites 2057–2075</h3>
          <div className="tier-bars">
            {Object.entries(CHANNEL_LABELS)
              .filter(([k]) => k !== 'transition_tax' || headline.gdp_channels_2040_pct[k])
              .map(([k, label]) => (
              <div key={k} className="tier-bar-row">
                <span>
                  {label}
                  {channelRange(k)}
                </span>
                <strong>{fmt(headline.gdp_channels_2040_pct[k] ?? 0, 2)} %</strong>
              </div>
            ))}
          </div>

          <div className="subbox">
            <h4>CapiModel — Solvabilité retraites 2057–2075</h4>
            <div className="pension-grid">
              <div>
                <small>Dette transition 2056</small>
                <strong>{headline.pension_tail.debt_2056_md.toFixed(1)} Md€</strong>
              </div>
              <div>
                <small>Fonds Capi K 2056</small>
                <strong>{headline.pension_tail.capi_2056_md.toFixed(1)} Md€</strong>
              </div>
              <div>
                <small>Pic dette transition</small>
                <strong>
                  {headline.pension_tail.peak_debt_md.toFixed(1)} Md€ (
                  {headline.pension_tail.peak_debt_year})
                </strong>
              </div>
              <div>
                <small>Extinction dette / Ratio 2056</small>
                <strong>
                  {headline.pension_tail.debt_free_year ?? 'Non soldée <= 2075'} ·{' '}
                  {headline.pension_tail.solvency_ratio_2056.toFixed(2)}×
                </strong>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="panel-card">
        <h3>Incidence ménages par décile de niveau de vie (bande centrale)</h3>
        {microsim && microsim.available ? (
          <>
            <p className="muted-note">
              {microsim.coverage_note || microsim.modelled_tail_note}
            </p>
            <p className="muted-note">
              Montants agrégés sur le panel (année {microsim.year}, + = prélèvements nets sauf
              salaires) : impôts directs et prestations <strong>{fmtMd(microsim.r_stat_meur)}</strong>
              {microsim.r_tva_meur !== undefined && (
                <>
                  {' '}
                  · TVA ({fmtPts(microsim.vat_points)}) <strong>{fmtMd(microsim.r_tva_meur)}</strong>
                  {microsim.tva_indexation_meur !== undefined && (
                    <>
                      {' '}
                      · pensions et prestations qui suivent les prix{' '}
                      <strong>{fmtMd(-microsim.tva_indexation_meur)}</strong>
                    </>
                  )}
                </>
              )}
              {microsim.r_lvt_incremental_meur !== undefined && (
                <>
                  {' '}
                  · taxe sur la valeur du sol incrémentale{' '}
                  <strong>{fmtMd(microsim.r_lvt_incremental_meur)}</strong>
                </>
              )}
              {microsim.r_equinoxe_meur !== undefined && (
                <>
                  {' '}
                  · pensions en moins, après impôts et prestations : Équinoxe 2025{' '}
                  <strong>{fmtMd(microsim.r_equinoxe_meur)}</strong>, âge légal{' '}
                  <strong>{fmtMd(microsim.r_legal_age_meur)}</strong>
                </>
              )}
              {microsim.r_wage_pass_through_meur !== undefined && (
                <>
                  {' '}
                  · long terme : salaires nets{' '}
                  <strong>{fmtMd(wageTotalMeur, true)}</strong> (transmission {ptLabel} des baisses de
                  cotisations employeurs, hypothèse)
                </>
              )}
              . {microsim.modelled_tail_note}
            </p>
            {hasEmployerCut && ptOptions.length > 0 && (
              <div
                className="filter-pills"
                role="group"
                aria-label="Transmission aux salaires (vue long terme)"
                aria-describedby="pass-through-note"
              >
                <small className="muted-note" id="pass-through-note">
                  Vue long terme : part des baisses de cotisations employeurs transmise aux salaires
                  (hypothèse ; la vue statutaire correspond à 0 %)
                </small>
                {ptOptions.map((o) => (
                  <button
                    key={o}
                    type="button"
                    className={`pill-btn ${pt === o ? 'active' : ''}`}
                    onClick={() => setPassThrough(o)}
                    aria-pressed={pt === o}
                  >
                    {Math.round(100 * o)} %{o === ptCentral ? ' (central)' : ''}
                  </button>
                ))}
              </div>
            )}
            <div className="table-scroll">
              <table className="incidence-table">
                <thead>
                  <tr>
                    <th>Cellule</th>
                    <th>n non pondéré</th>
                    <th>Garde ≥ 30</th>
                    <th>Δ revenu disp. (€/an/ménage)</th>
                    <th>Δ %</th>
                    <th>dont impôts directs et prestations</th>
                    <th>dont TVA</th>
                    <th title="Hausse des pensions et des prestations qui suivent les prix, à partir de la deuxième année.">
                      dont revalorisation (prix)
                    </th>
                    <th>dont taxe sol incr.</th>
                    <th>dont pensions Équinoxe 2025</th>
                    <th title="Pensions non versées pendant les années de travail en plus. Les salaires gagnés ne sont pas comptés.">
                      dont âge légal
                    </th>
                    <th title="Part estimée des baisses de cotisations employeurs transmise aux salaires nets (hypothèse, hors vue statutaire)">
                      + salaires (long terme, {ptLabel})
                    </th>
                    <th>Δ % long terme ({ptLabel})</th>
                    <th>Queue Pareto modélisée</th>
                  </tr>
                </thead>
                <tbody>
                  {[...microsim.deciles, ...microsim.pareto_tail].map((row) => (
                    <tr key={row.id}>
                      <td>
                        <strong>{row.id}</strong>
                      </td>
                      <td>{row.unweighted_n}</td>
                      <td>{row.passes_30_guard ? 'OK' : 'Alerte'}</td>
                      <td className={row.eur_yr >= 0 ? 'pos' : 'neg'}>{fmtEur(row.eur_yr)}</td>
                      <td>{fmtPct(row.pct_ndv)}</td>
                      <td>{fmtEur(row.eur_yr_direct)}</td>
                      <td>{fmtEur(row.eur_yr_tva)}</td>
                      <td>{fmtEur(row.eur_yr_tva_indexation)}</td>
                      <td>{fmtEur(row.eur_yr_tvs_incr)}</td>
                      <td>{fmtEur(row.eur_yr_equinoxe)}</td>
                      <td>{fmtEur(row.eur_yr_age_legal)}</td>
                      <td>{fmtEur(wageOf(row))}</td>
                      <td>{fmtPct(pctLongRunOf(row))}</td>
                      <td>{row.contains_modelled_tail ? 'Oui (I5/I6/W3)' : 'Non'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        ) : (
          <p className="muted-note">
            Aucune incidence micro-statutaire disponible pour ce scénario.
          </p>
        )}
      </div>
    </div>
  )
}
