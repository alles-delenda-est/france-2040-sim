// A box for a table wider than the screen. Says so only when the table really is wider.

import { useEffect, useRef, useState } from 'react'

export default function SlidingBox({ label, className = '', children }) {
  const ref = useRef(null)
  const [slides, setSlides] = useState(false)
  useEffect(() => {
    const box = ref.current
    const watcher = new ResizeObserver(() => setSlides(box.scrollWidth > box.clientWidth + 1))
    watcher.observe(box)
    if (box.firstElementChild) watcher.observe(box.firstElementChild)
    return () => watcher.disconnect()
  }, [])
  return (
    <>
      <div ref={ref} className={`table-scroll ${className}`} tabIndex={0} role="region" aria-label={label}>
        {children}
      </div>
      {slides && <small className="muted-note">Le tableau glisse sur le côté.</small>}
    </>
  )
}
