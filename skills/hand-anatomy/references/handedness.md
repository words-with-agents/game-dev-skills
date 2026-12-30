# Distinguish side, reflection and orientation

Use the [four views](sides.svg) with fingers up and mirroring disabled. The right palm has its thumb on the viewer's right. Turning that same hand over puts the thumb on the viewer's left. A selfie or horizontally flipped viewmodel reverses this cue.

## Side in 3D

Convert positions and ordinary directions to right-handed coordinates first. The script negates Z for LH inputs. Translate points only. Normalize the wrist rays:

```text
i = unit(index MCP − wrist)
l = unit(little MCP − wrist)
F = unit(i + l)
A = unit(i − l)
N = unit(i × l)
s = dot(N, measured_palmar_direction)
```

F points along the palm, A across it toward the index. On a human-like hand with verified landmark labels, positive s supports right and negative s supports left. Expect the palmar direction to align with N on the right, −N on the left. Near zero, check marker placement and palm cupping first. The independent palm direction must come from the actual mesh or a calibrated marker. A flat unlabeled skeleton alone leaves a front/back ambiguity.

Test on a right palm with wrist at the origin, index base at (1,2,0), little base at (−1,2,0) and palm facing +Z. The cross product points +Z. A 180° rotation about Y reverses X and Z together and preserves side. Reflecting X alone reverses side. A change of basis is different again, since every vector and the declared coordinate convention must change together.

## Transform checks

- Inspect the accumulated linear part L of the hand transform. A negative determinant within one convention means an odd reflection. A positive determinant alone cannot verify side or a correct grip. Two reflections cancel. Inspect ancestors, bone names and the source mesh when the signs look fine.
- For a coordinate conversion C, transform points and directions consistently. Under column-vector convention, change a rotation expressed in the same source basis on both ends with `C R C⁻¹`. For different parent and child bases use their respective conversion matrices. Transform actual surface normals by `inverse(L)ᵀ` and normalize.
- When authoring the opposite hand, mirror the geometry or desired landmarks in the character's sagittal plane, then construct a proper rotation from each hand's calibrated local axes. Remap bone names and skin bindings. A negative scale in a live bone chain can contaminate the child basis.
- Verify rest and animation separately. Reversed rest usually implicates import, marker direction, side mapping or mesh winding. A correct rest with a sudden flip suggests a pole singularity, constraint space, animation overwrite or interpolation issue. For quaternions align signs before interpolation and compare orientations using the absolute dot product.
