import React from 'react'

const DOCS_URL = 'https://github.com/alles-delenda-est/france-2040-sim/blob/main/docs/'

/** Link to a document of the repository's docs/ folder. */
export default function DocLink({ file, children }) {
  return (
    <a href={DOCS_URL + file} target="_blank" rel="noopener noreferrer">
      {children ?? `docs/${file}`}
    </a>
  )
}
