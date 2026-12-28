// Lines over 2026-2056. Drawn at the real width of its box, so that text keeps its size on a phone.
// The legend gives the figures of the year chosen in the section, or of the year under the pointer
// (or reached with the arrow keys). Every chart also has its table.

import { useEffect, useId, useRef, useState } from 'react'
import { fmt, signed as withSign } from '../../format.js'
import DataTable from './DataTable.jsx'
import { niceScale } from './data.js'

const HEIGHT = 190
const MARGIN = { right: 14, top: 10, bottom: 24 }
const X_TICKS = [2026, 2036, 2046, 2056]

function useWidth() {
  const ref = useRef(null)
  const [width, setWidth] = useState(0)
  useEffect(() => {
    const watcher = new ResizeObserver(([entry]) => setWidth(Math.round(entry.contentRect.width)))
    watcher.observe(ref.current)
    return () => watcher.disconnect()
  }, [])
  return [ref, width]
}

export function LineKey({ color, dash, area }) {
  return (
    <svg className="hh-key" width="22" height="10" aria-hidden="true">
      {area ? (
        <rect width="22" height="10" fill={color} opacity={area} />
      ) : (
        <line x1="1" x2="21" y1="5" y2="5" stroke={color} strokeWidth="2.5" strokeDasharray={dash} />
      )}
    </svg>
  )
}

/**
 * `series`, in reading order: [{ id, label, color, dash, points: [{x, y}], stopYear }]; `stopYear`: debt restructured.
 * `areas`: [{ label, color, opacity, points: [{x, low, high}], format }], spans drawn from the back.
 * `limit`: { y, label }, a dashed line. `top`: highest value drawn; spans are cut there.
 * `format`: writes a value in full, for the legend and the table (by default: digits and unit).
 * `markers`: a dot on each point, when only some years are computed.
 */
export default function LineChart({
  title,
  subtitle = null,
  unit,
  format = null,
  digits = 1,
  signed = false,
  series,
  areas = [],
  limit = null,
  top = null,
  year,
  zero = false,
  minSpan = 0,
  markers = false,
  note = null,
}) {
  const [boxRef, width] = useWidth()
  // The year under the finger or the keys, forgotten when the year of the section changes
  const [picked, setPicked] = useState(null)
  const pointed = picked?.section === year ? picked.x : null
  const setPointed = (x) => setPicked(x === null ? null : { x, section: year })
  const titleId = useId()

  const shown = series.filter((s) => s.points.length > 0)
  const years = [...new Set(shown.flatMap((s) => s.points.map((p) => p.x)))].sort((a, b) => a - b)
  if (years.length === 0) return null
  const show = signed ? withSign : fmt
  const text = (v) => {
    if (v === undefined) return '–'
    return format ? format(v) : `${show(v, digits)}${unit ? `\u00a0${unit}` : ''}`
  }

  const values = [
    ...shown.flatMap((s) => s.points.map((p) => p.y)),
    ...areas.flatMap((a) => a.points.flatMap((p) => [p.low, p.high])),
    ...(zero ? [0] : []),
    ...(limit ? [limit.y] : []),
  ].map((v) => (top === null ? v : Math.min(v, top)))
  const scale = niceScale(values, { minSpan })
  const [minX, maxX] = [2026, 2056]
  // Room for the longest number on the axis: about 7 px a character at 12 px
  const labels = scale.ticks.map((t) => show(t, scale.digits))
  const PAD = { ...MARGIN, left: Math.max(36, 7.2 * Math.max(...labels.map((l) => l.length)) + 8) }
  const plotW = Math.max(width - PAD.left - PAD.right, 1)
  const toX = (x) => PAD.left + ((x - minX) / (maxX - minX)) * plotW
  const toY = (y) =>
    PAD.top + ((scale.max - Math.min(y, scale.max)) / (scale.max - scale.min)) * (HEIGHT - PAD.top - PAD.bottom)
  const line = (points) =>
    points.map((p, i) => `${i ? 'L' : 'M'}${toX(p.x).toFixed(1)} ${toY(p.y).toFixed(1)}`).join('')

  const nearest = (x) => years.reduce((a, b) => (Math.abs(b - x) < Math.abs(a - x) ? b : a))
  const active = pointed ?? nearest(year)
  const at = (s, x) => s.points.find((p) => p.x === x)?.y
  const valueText = (s, x) => {
    const v = at(s, x)
    return v === undefined && s.stopYear && x >= s.stopYear ? `dette restructurée vers ${s.stopYear}` : text(v)
  }
  const spanText = (a, x) => {
    const p = a.points.find((q) => q.x === x)
    if (!p) return '–'
    return a.format ? a.format(p) : `${show(p.low, digits)} à ${text(p.high)}`
  }

  const onPointer = (e) => {
    const x = e.clientX - e.currentTarget.getBoundingClientRect().left
    setPointed(nearest(minX + ((x - PAD.left) / plotW) * (maxX - minX)))
  }
  const onKey = (e) => {
    const i = years.indexOf(active)
    const next = {
      ArrowRight: i + 1,
      ArrowUp: i + 1,
      ArrowLeft: i - 1,
      ArrowDown: i - 1,
      Home: 0,
      End: years.length - 1,
    }[e.key]
    if (next === undefined) return
    e.preventDefault()
    setPointed(years[Math.min(Math.max(next, 0), years.length - 1)])
  }

  return (
    <div className="hh-chart">
      <h4 id={titleId}>{title}</h4>
      {subtitle && <small className="muted-note">{subtitle}</small>}
      <div
        ref={boxRef}
        className="hh-plot"
        role="slider"
        tabIndex={0}
        aria-labelledby={titleId}
        aria-valuemin={years[0]}
        aria-valuemax={years[years.length - 1]}
        aria-valuenow={active}
        aria-valuetext={`${active} : ${shown
          .map((s) => `${s.label}, ${valueText(s, active)}`)
          .concat(areas.map((a) => `${a.label}, ${spanText(a, active)}`))
          .join(' ; ')}`}
        onPointerMove={onPointer}
        onPointerDown={onPointer}
        onPointerLeave={(e) => e.pointerType === 'mouse' && setPointed(null)}
        // The browser takes over to scroll the page: the finger was not choosing a year
        onPointerCancel={() => setPointed(null)}
        onKeyDown={onKey}
        onBlur={() => setPointed(null)}
      >
        <svg width={width} height={HEIGHT} aria-hidden="true">
          {width > 0 && (
            <>
              {scale.ticks.map((t, i) => (
                <g key={t}>
                  <line
                    x1={PAD.left}
                    x2={width - PAD.right}
                    y1={toY(t)}
                    y2={toY(t)}
                    className={t === 0 ? 'hh-zero' : 'hh-grid'}
                  />
                  <text x={PAD.left - 6} y={toY(t) + 4} textAnchor="end" className="hh-tick">
                    {labels[i]}
                  </text>
                </g>
              ))}
              {X_TICKS.map((x) => (
                <text
                  key={x}
                  x={toX(x)}
                  y={HEIGHT - 6}
                  textAnchor={x === maxX ? 'end' : 'middle'}
                  dx={x === maxX ? PAD.right - 2 : 0}
                  className="hh-tick"
                >
                  {x}
                </text>
              ))}
              {areas.map((a) => (
                <g key={a.label}>
                  <path
                    d={`${line(a.points.map((p) => ({ x: p.x, y: p.high })))}${line(
                      [...a.points].reverse().map((p) => ({ x: p.x, y: p.low })),
                    ).replace('M', 'L')}Z`}
                    fill={a.color}
                    opacity="0.16"
                  />
                  {['low', 'high'].map((edge) => (
                    <path
                      key={edge}
                      d={line(a.points.map((p) => ({ x: p.x, y: p[edge] })))}
                      fill="none"
                      stroke={a.color}
                      strokeOpacity="0.55"
                    />
                  ))}
                </g>
              ))}
              {limit && (
                <>
                  <line
                    x1={PAD.left}
                    x2={width - PAD.right}
                    y1={toY(limit.y)}
                    y2={toY(limit.y)}
                    className="hh-limit"
                  />
                  <text x={PAD.left + 4} y={toY(limit.y) + 14} className="hh-tick">
                    {limit.label}
                  </text>
                </>
              )}
              <line x1={toX(active)} x2={toX(active)} y1={PAD.top} y2={HEIGHT - PAD.bottom} className="hh-cursor" />
              {[...shown].reverse().map((s) => (
                <path
                  key={s.id}
                  d={line(s.points)}
                  fill="none"
                  stroke={s.color}
                  strokeWidth={s.dash ? 2 : 2.5}
                  strokeDasharray={s.dash}
                  strokeLinejoin="round"
                  strokeLinecap={s.dash ? 'butt' : 'round'}
                />
              ))}
              {[...shown].reverse().map((s) => {
                const end = s.points[s.points.length - 1]
                return (
                  <g key={s.id} fill={s.color} className="hh-dots">
                    {markers &&
                      s.points.map((p) => <circle key={p.x} cx={toX(p.x)} cy={toY(p.y)} r="3.5" />)}
                    {at(s, active) !== undefined && <circle cx={toX(active)} cy={toY(at(s, active))} r="5" />}
                    {/* A cross where the debt is restructured and the line stops */}
                    {s.stopYear && (
                      <path
                        d={`M${toX(end.x) - 5} ${toY(end.y) - 5}l10 10m0 -10l-10 10`}
                        stroke={s.color}
                        strokeWidth="2.5"
                      />
                    )}
                  </g>
                )
              })}
            </>
          )}
        </svg>
      </div>
      <div className="hh-readout">
        <span className="hh-readout-year">{active}</span>
        <ul>
          {shown.map((s) => (
            <li key={s.id}>
              <LineKey color={s.color} dash={s.dash} />
              <span>{s.label}</span>
              <strong>{valueText(s, active)}</strong>
            </li>
          ))}
          {areas.map((a, i) => (
            <li key={a.label}>
              {/* Spans lie on top of each other: the last one looks darker */}
              <LineKey color={a.color} area={0.16 * (i + 1) + 0.12} />
              <span>{a.label}</span>
              <strong>{spanText(a, active)}</strong>
            </li>
          ))}
        </ul>
      </div>
      {shown.some((s) => s.stopYear) && (
        <small className="muted-note">La croix marque la dernière année calculée avant une restructuration de la dette.</small>
      )}
      {(note || scale.min > 0) && (
        <small className="muted-note">
          {[note, scale.min > 0 && "L'axe ne part pas de zéro."].filter(Boolean).join(' ')}
        </small>
      )}
      <DataTable
        caption={`${title}${unit ? ` (${unit})` : ''}`}
        rows={years}
        columns={[
          { label: 'Année', value: (x) => x },
          ...shown.map((s) => ({ label: s.label, value: (x) => valueText(s, x) })),
          ...areas.map((a) => ({ label: a.label, value: (x) => spanText(a, x) })),
        ]}
      />
    </div>
  )
}
