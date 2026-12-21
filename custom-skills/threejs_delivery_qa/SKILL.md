# Three.js Delivery QA Gate

## Start from the playbook

- Read `~/workspace/custom-skills/threejs-motion-mastery/SKILL.md` with `muse.read` before building or fixing a scene, then open the detail file it points to for the topic at hand.

- Treat this skill as the delivery gate only. Take recipes, numbers, and style guidance from the playbook detail files instead of reinventing them here.

- Write new verified lessons back into the playbook detail file for that topic. Keep this gate short and free of session logs.

## Look at the frames before the user does

- Render a frame grid that covers every shot, including the shot that faces away from the main set, the reaction close-up, and the first and last seconds.

- Put the grid beside a grid from the reference when the user gave one. Compare shape readability, set density to the frame edges, framing, and text placement, not just surface traits like aspect ratio or head size.

- Shrink the grid to phone thumbnail width and check that each character, expression, and action still reads. Enlarge or simplify what disappears instead of adding detail.

- Name the defects yourself before delivering. Hunt for unidentified floating objects, bodies without visible legs or steps, hair or faces that read as slabs and stickers, sparse or empty set edges, subjects cut by the frame, and text colliding with a character.

- Fix every defect the grid shows and render a fresh grid. Do not ship a version whose grid you have already judged weak and hope the user rates it kindly.

- Claim similarity to a reference only when the side-by-side grids support it. State the remaining gap in plain words when they do not.

## Make the audit measure, never assert

- Compute every audit number from the rendered scene itself, using world positions, bounding boxes, and distances after `updateMatrixWorld`. Never write an expected value, a constant zero, or a design ratio into the report as if it were measured.

- Report the worst value and the time it occurs, plus the sampling rate. Sweep fast motion well above render frame rate so spikes between frames cannot hide.

- Cover every character and prop in the shot list, including shadow figures, offscreen entrances, and the antagonist. An audit that checks only the hero proves nothing about the rest.

- Treat NaN, a missing pair, and an unparsed result as failures. A green report with an unmeasured field is worse than no report.

- Ground every set object by its bounding box. Flag anything whose base floats above the terrain unless the story says it flies.

## Check state leaks and known traps

- Reset the full transform and visibility in every pose function. A carry, sleep, or fall pose that sets rotation or hides a part must not leak that state into the next pose.

- Aim held lights by an explicit world direction each frame. A spotlight parented to a raised arm inherits the arm axis and ends up pointing at the sky.

- Switch lights by intensity and opacity, never by toggling visibility. Changing the light count recompiles shaders and causes hitches.

- Set `fog: false` on the moon, stars, and sky elements that sit beyond the fog range. Set `toneMapped: false` on text overlays and flash meshes so they keep their authored color.

- Call `updateProjectionMatrix()` on a shadow camera after changing its frustum bounds.

- Hide the iris and pupil in sleep poses and restore them on the normal path. A flattened eye white with a protruding iris still reads as awake.

## Deliver with evidence

- Send the finished file with its honest weaknesses named first, in the format the playbook records as playable on the user's device.

- During a long render, send a progress frame grid and a short status before the user has to ask. State the cause of the wait once.

- Treat a bug list the user brings as evidence. Verify each item against the code, admit the ones that hold, fix them, and show the re-rendered grid or re-measured audit as proof.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Render one hero shot at full quality and judge it before committing to a full length render. A weak hero shot predicts a weak film at a fraction of the cost.

- Keep a before and after grid pair for each fix round. The pair proves the repair and stops the same defect from returning unnoticed.
