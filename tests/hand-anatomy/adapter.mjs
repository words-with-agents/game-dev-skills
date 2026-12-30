import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { arrow, snapshot } from '../../skills/hand-anatomy/scripts/capture.mjs'
const { rest } = JSON.parse(readFileSync(new URL('../../skills/hand-anatomy/assets/examples/right.json', import.meta.url)))
const node = ([x, y, z]) => ({matrixWorld: {elements: [1,0,0,0, 0,1,0,0, 0,0,1,0, x,y,z,1]}})
const got = snapshot({ landmarks: rest.points.map(node), hand: node(rest.points[0]),
  backMarker: [0,0,-1], palmMarker: node([0,0,4]), elbow: node(rest.elbow), shoulder: rest.shoulder })
assert.deepEqual(got, rest)
assert.throws(() => arrow([0,0,0], [0,0,0]), RangeError)
assert.throws(() => snapshot({landmarks: []}), RangeError)
console.log("JS export OK")
