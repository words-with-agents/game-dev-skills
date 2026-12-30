# Construct and inspect a hand

Start from an open, relaxed hand with the thumb separated from the index. Compare [palm and back](sides.svg) and [joint numbering](landmarks.svg) at the same camera angle. Treat the drawing as a map and the approved character as the scale reference.

## From geometry to a moving rig

1. Block the palm as a shallow vault with a fleshy thumb base, a smaller little-finger pad, a thin wrist transition and a soft knuckle arc. Let the finger roots sit inside the palm. The webbing ends farther along the fingers than the hinge centers.
2. Place the four long fingers around the arc. Middle usually reaches farthest, little shortest. Keep small differences between index and ring. Use distinct proximal, middle and distal lengths. Transfer ratios from the intended silhouette instead of cloning one finger four times.
3. Place the thumb base low on the radial side of the palm. Give it a mobile metacarpal, two phalanges and a web to the index. Opposition swings the pad toward the other pads and rolls the nail outward. A fifth parallel finger cannot produce this motion.
4. Put nails on the dorsal surface and skin pads on the palmar surface. Model enough loops around bent knuckles to preserve outside volume without filling the inside crease. Avoid weights bleeding between adjacent fingers or across the thumb web.
5. Check every local axis by flexing one control a small known amount. Record the sign on each side. Curl should bring a fingertip toward the palm. Use MCP spread, then mainly hinge flexion at PIP and DIP. Inspect a loose fist for crossing tips and a pinching thumb for twisted skin.

## Isolate deformations

| Observation | First experiment |
| --- | --- |
| Thumb starts on the wrong side | Inspect the unposed mesh, side labels, rest markers and mirror operations |
| Bones are correct but a fingertip is long | Overlay the evaluated mesh and endpoint. Isolate weights, duplicated geometry and tip offsets |
| Wrist collapses while turning a handle | Disable twist corrections one by one. Inspect twist bone weights, bind transforms and parent scale |
| Finger folds at the nail | Check whether a terminal marker was animated as a real joint |
| Hand looks wrong only in first person | Compare external and game cameras, viewmodel FOV, mirrored render passes and near-plane clipping |
| Only the remote avatar fails | Compare replication space, animation phase and the order of network interpolation and IK |

For a stylized character, preserve its approved proportions and intentional asymmetry. On a mitten or four-digit creature, use the actual thumb side, surface markers, contacts and wrist reach. Skip the fixed 21-point test unless all landmarks have a legitimate counterpart.
