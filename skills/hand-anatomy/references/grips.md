# Grips and two-bone arms

## Pick the owner

For a tool driven by a hand animation, attach the prop once to the dominant hand and drive the support hand from a second socket on the prop. For a world-fixed rail or a physics object, the prop can drive both hands. Avoid a dependency cycle. Preserve the object's world transform when ownership changes.

Save an approved grip offset per side. In column-vector convention let H be the hand's world transform and G the grip's world transform at calibration. Store `K = inverse(G) H`. At runtime compute `H_goal = G_now K`. Convert to parent space with `inverse(parent_world) H_goal`. Compare the expected palm and longitudinal axes derived from this goal with the actual final hand. Avoid calibrating from a known bad pose.

## Apply a proposed alignment

With independent palms and a target, JSON samples may include `grip_delta`. For the measured normal n, project forward into the palm plane and normalize to get f. Place `[f × n, f, n]` as columns of the source frame S. Build D in the same way from the desired axes. The rotation `R = D Sᵀ` has determinant +1. The translation `b = desiredWrist − R measuredWrist` keeps the supplied pivot. Without a target position the current wrist stays fixed.

Apply `R p + b` to **world points** and `R v` to directions in the original capture space. The JSON stores rows multiplying column vectors. For a world hand transform, premultiply by the rigid delta once and feed that goal to IK. Never apply the delta independently to every local bone. Recompute from the original pose, without accumulating corrections. A marker tilted relative to the rig can leave residual error. Verify before baking anything.

A rigid fit estimates orientation and placement only. It cannot change side, reach, weights, finger flexion or collision. The script omits it for several unreliable inputs, including a reflected basis or excessive segment drift. Review gaps, especially missing basis data, before using it.

## Stabilize the elbow

Let S be shoulder, W desired wrist, P pole point and a, b the calibrated upper and lower arm lengths. Use one solver and one previous bend plane per side.

1. Compute `u = unit(W − S)` and clamp distance d inside `(|a−b|, a+b)` by a small rig-scale epsilon. If the distance vanishes, use the previous valid reach direction. Move the prop or shoulder when the contact is outside reach.
2. Project `P − S` perpendicular to u and normalize to v. Near a singularity, project the previous stable bend direction onto the new plane. Fall back to an authored rest hint when necessary. Keep continuity through full extension.
3. Compute `x = (a² − b² + d²)/(2d)`, `h = sqrt(max(0,a² − x²))` and `E = S + x u + h v`. Aim the actual local rest axes along S→E and E→clamped wrist. Preserve scale.
4. Apply the wrist goal and distribute longitudinal twist using the rig's supported roll bones. Inspect elbow and wrist seams. Keep a single final writer for each controlled joint.

## Shape the contact

Inspect the [profile diagrams](grips.svg). Start with a relaxed open pose. Seat a primary palm pad, then curl the finger bases and distal joints without unseating that contact. Oppose the thumb. Sample actual skin positions after constraints and deformation.

| Action | Contact and motion cues |
| --- | --- |
| Cylinder or rope | Wrap successive pads at different depths around the radius. Keep the thumb outside the fingers |
| Pinch or small switch | Use thumb and index pads facing one another. Keep the other digits loosely curled |
| Flat push | Align palm toward the surface, allow natural spread, avoid burying fingertips |
| Two-handed carry | Use two grip frames with appropriate spacing. Include torso or shoulder motion for out-of-reach lifts |
| Release and handoff | Open the pads before separating. Transfer ownership once and retire inactive contact constraints |

Measure gap along the outward surface normal and slide in its tangent plane. A few good contact points cannot rule out intersections elsewhere. Inspect the deformed mesh or run the engine's collision queries on the remaining pads, knuckles and prop.
