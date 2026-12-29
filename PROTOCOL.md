# Protocol and data dictionary

## Rollouts

The frozen OpenVLA-OFT LIBERO-Spatial policy received the task instruction, external and wrist RGB observations and eight proprioceptive values. The model did not receive task IDs, camera angles, masks or simulator geometry. The wrist mount stayed fixed. The first external observation was assessed after image reorientation, JPEG processing, resizing and center cropping to 90% of the area, before the first policy query.

The evaluation used BF16, SDPA and an L1 action head. After resetting to the chosen simulator state, ten settling steps preceded the first query. Each query produced eight actions at 20 Hz. The limit was 220 executed actions or 28 queries. Success followed the simulator's bowl-on-plate predicate without a separate gripper-release requirement. Of 1,800 scored episodes, 1,747 succeeded and 53 timed out. Setup checks and interrupted attempts are excluded.

One reset issue affected drawer layouts during setup. Repeated hard resets accumulated placement samplers. The evaluation restored the sampler history for each initial-state index to match the geometry scan and checked the physical state before scoring. Anyone rebuilding the simulator should verify matched states and first frames rather than relying on the seed alone.

## Conditions

IDs are zero-based. All ten tasks require putting a specified black bowl on a plate. The layouts differ in target position, height, occlusion and language.

| Round | Layouts | State IDs per layout | Camera angles (degrees) | Rows |
| --- | --- | --- | --- | ---: |
| Pilot | 0–2 | 0–9 | yaw 0, 3, 6, 10 | 120 |
| Expanded | 0–9 | 0–19 | yaw 0, ±3, ±6, ±10 | 1,400 |
| Expanded | 0–9 | 0–9 | orbit ±10, ±20 | 400 |

Yaw rotates the external camera about its local Y axis at a fixed center. Orbit rotates the camera center and orientation around a vertical world axis through the same workspace reference for every layout. For native center p, camera-to-world rotation R and reference P, yaw uses (p, R Ry(a)) and orbit uses (P + Rz(a)(p − P), Rz(a) R). The reference P is the intersection of the native optical axis with x = 0, approximately (0, 0, 1.078492) m. The native center is about (0.658613, 0, 1.610350) m. Both motions share the same 0° reference. Equal angles do not imply equal image displacements.

## CSV columns

- `task, state, family, angle` uniquely identify each condition within a round. The seed is 7 + 100 × task + state. Success is binary. Steps count executed actions, queries count policy calls.
- In the expanded run, target and plate classes measure framing of the projected object in the first external policy input. A means fully in frame, B partially clipped, C entirely out of frame. These describe the projection before considering occlusion.
- The two clear flags require class A and a nonempty isolated mask equal to the object's visible scene mask pixel for pixel. Masks come from single-sample segmentation aligned with the policy crop. One occluded pixel can exclude an otherwise useful state.
- In the output, baseline and success are counts for the same n pairs. Lost and gained count discordant pairs. Lost_outside counts losses where the perturbed target is C. Delta_pp is the change in percentage points. Blank estimates denote zero eligible pairs.

## Tests and selection

For each nonzero angle, pair by layout and state against yaw 0°. Every row in a comparison has equal weight. Evaluate all pairs, pairs with clear targets at both endpoints, and pairs with both objects clear at both endpoints. The two-sided exact McNemar test uses twice the lower binomial tail under equal odds on discordant pairs, capped at one. Holm adjustment keeps all 30 planned slots, including the two empty strata. The layout exclusion control only recomputes descriptive contrasts. The same control can be reused across angles, so the 1,600 pairs are not independent observations.

Pilot outcomes informed this design. The expanded run includes the pilot states and is not an independent replication. Visibility filtering can remove entire layouts. No new inference is performed here.
