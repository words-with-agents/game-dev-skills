# Acceptance checklist

Use the smallest repeatable scenario. Keep actor, camera, scale, time, prop and input fixed between comparisons. Save temporary captures outside the installed skill.

1. Inspect both open hands, then a loose fist and the target interaction. Include approach, first contact, load, fastest motion, extreme reach, interruption and release. Record frames on either side of any pop. Inspect transitions at normal and low frame rates.
2. Capture the player camera, external front, external side, palm and back. Temporarily isolate one mesh to expose a doubled hand or an occluded thumb. Mark whether a view is mirrored. Repeat first-person checks at the supported FOV extremes. For networked games compare the owner's viewmodel and a remote player's avatar.
3. Export final joint positions, calibrated surface normals and grip data for both sides. Check rest before motion, then side, length, wrist, finger curl and contact. Review flagged frames in the actual mesh. Check the original failed pose still triggers a diagnostic or reproduces the visible defect.
4. Fix a single root cause. Replay the same samples. Inspect signed palm error, drift, hinge directions, contact and jump flags. Compare the finger silhouettes and thumb web. Check unrelated actions using the same rig.
5. Record what passed, what was skipped and why. A numeric pass covers the supplied markers. A render proves only what that camera shows. Require both for a claim of full visual and numeric verification.

## Report template

- Reproduction, character side and first bad stage
- Root cause and minimal correction
- Before/after frame IDs and measurements in declared units
- Views and actions inspected, including an independent side view
- Remaining gaps, untested engines and unresolved defects
