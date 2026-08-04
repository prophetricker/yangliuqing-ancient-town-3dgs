# PLY WebXR Point-Cloud Preview

## Goal

Make the reconstructed room point cloud enterable in the existing local WebXR page so the method can be validated on a desktop browser and Quest 3S. This is a feasibility preview, not a dense mesh or production scene.

## Scope

- Use `assets/video_reconstruction_8356a32/points3D_global_1pct_trimmed.ply` as the only scene asset.
- Display the colored vertices as a Three.js `Points` object.
- Preserve the existing desktop drag-to-look behavior and WebXR entry button.
- Start at one fixed observation point near the point-cloud center.
- Keep the local HTTP serving workflow; do not upload source video or images.
- Show a compact loading/error state when the asset cannot be fetched or parsed.

Out of scope:

- Blender conversion, mesh reconstruction, textures, collision, locomotion, or multiple observation points.
- Runtime PLY editing or cloud services.

## Architecture

1. Copy the trimmed PLY into the WebXR asset tree.
2. Add a small binary little-endian PLY parser that reads the vertex count and the `x/y/z` plus `red/green/blue` properties from the header.
3. Build a `THREE.BufferGeometry` with `position` and normalized `color` attributes.
4. Render it with `THREE.PointsMaterial` using vertex colors, a fixed size, and size attenuation tuned for desktop and Quest.
5. Compute the geometry bounds, center it, apply a conservative scale, and place the camera from `scene.json`.
6. Reuse the current renderer, `local-floor` reference space, status element, and animation loop.

## Data and Error Handling

- The parser rejects non-binary or missing position/color properties with a readable error.
- HTTP failures and malformed PLY data update `#status` to the existing error state.
- The page must remain usable on desktop even when WebXR is unavailable; the VR button reports the browser capability.

## Acceptance Checks

- Desktop page loads the PLY without console errors and shows a colored point cloud within five seconds on the local machine.
- Dragging changes the desktop view while the point cloud remains centered.
- `Enter VR` is offered when the browser reports immersive VR support.
- The point cloud uses no more than the supplied 25,029 trimmed vertices and does not request any remote asset.
- Existing static HTTP serving continues to work from `scripts/serve_quest_webxr.ps1`.

## Verification

- Run a local static server and load the page in a real browser.
- Use a browser screenshot and console check to confirm nonblank rendering and no asset/parser errors.
- Open the same URL in Quest 3S when the device and browser security context permit WebXR; record any HTTPS/ADB transport blocker separately from scene rendering.
