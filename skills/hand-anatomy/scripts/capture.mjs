// Pass evaluated world positions or Three.js Object3D nodes. No runtime imports.
// Snapshot after updating the world matrices of all participating scene roots.
function xyz(value) {
  let a = value
  if (value?.matrixWorld?.elements) {
    a = Array.from(value.matrixWorld.elements).slice(12, 15)
  } else if (value && 'x' in Object(value)) {
    a = [value.x, value.y, value.z]
  }
  if (!Array.isArray(a) || a.length !== 3 || !a.every(Number.isFinite))
    throw new TypeError('Expected a finite world point or Object3D')
  return [...a]
}

export function arrow(start, end) {
  const a = xyz(start)
  const v = xyz(end).map((x, i) => x - a[i])
  const size = Math.hypot(...v)
  if (size <= 1e-10) throw new RangeError('Coincident markers')
  return v.map(x => x / size)
}

export function snapshot({ landmarks, hand, backMarker, palmMarker, ...extra }) {
  if (!Array.isArray(landmarks) || landmarks.length !== 21)
    throw new RangeError('Map all 21 landmarks in index order')
  const result = { ...extra, points: landmarks.map(xyz) }
  if (backMarker != null || palmMarker != null)
    result.palm = arrow(backMarker, palmMarker)
  if (hand != null) {
    const m = Array.from(hand.matrixWorld.elements)
    if (m.length !== 16) throw new RangeError('Expected a column-major Matrix4')
    result.basis = [0, 4, 8].map(i => xyz(m.slice(i, i + 3)))
  }
  for (const key of ['shoulder', 'elbow', 'pole']) {
    if (key in result) result[key] = xyz(result[key])
  }
  // Other optional fields (contacts, target, thumb_axis) are plain JSON data.
  return JSON.parse(JSON.stringify(result))
}
