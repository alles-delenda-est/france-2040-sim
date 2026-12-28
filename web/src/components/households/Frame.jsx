// A titled section that never takes the rest of the Atlas down with it.

import { Component } from 'react'

export const Message = ({ children }) => (
  <p className="hh-warning" role="status">
    {children} Le reste de l&apos;Atlas fonctionne normalement.
  </p>
)

const Frame = ({ id, title, children }) => (
  <section id={id} className="households" aria-labelledby={`${id}-titre`}>
    <h2 id={`${id}-titre`}>{title}</h2>
    {children}
  </section>
)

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
    console.error(`${this.props.id} :`, error)
  }

  render() {
    if (!this.state.failed) return this.props.children
    return <Message>Ces résultats ne peuvent pas être affichés : le fichier est incomplet.</Message>
  }
}

/** `file`: what useDataFile returns. `choice`: the reader's choices, to try again after a failure. */
export default function DataSection({ id, title, file, choice, children }) {
  return (
    <Frame id={id} title={title}>
      {file.status === 'loading' && <p className="muted-note">Chargement…</p>}
      {file.status === 'absent' && <Message>Ces résultats ne sont pas encore publiés.</Message>}
      {file.status === 'error' && <Message>Ces résultats n&apos;ont pas pu être lus.</Message>}
      {file.status === 'ready' && (
        <Guard id={id} choice={choice}>
          {children(file.data)}
        </Guard>
      )}
    </Frame>
  )
}

/** `folded`: closed until the reader opens it. */
export const Part = ({ id, title, folded = false, children }) =>
  folded ? (
    <section className="panel-card" aria-labelledby={id}>
      <details className="hh-fold">
        <summary>
          <h3 id={id}>{title}</h3>
        </summary>
        <div className="hh-part">{children}</div>
      </details>
    </section>
  ) : (
    <section className="panel-card hh-part" aria-labelledby={id}>
      <h3 id={id}>{title}</h3>
      {children}
    </section>
  )

export const PackageSelect = ({ scenarios, value, onChange }) => (
  <label className="hh-select-package">
    <span>Paquet</span>
    <select value={value} onChange={(e) => onChange(e.target.value)}>
      {scenarios.map((s) => (
        <option key={s.id} value={s.id}>
          {s.label}
        </option>
      ))}
    </select>
  </label>
)
