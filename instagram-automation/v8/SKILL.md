# V8 premium hybrid human acting — approved development standard

Status: experimental, not production. Preserve V5.1 publishing until an actual rendered motion sample is approved. Do not use paid APIs for development tests.

## Locked identity
Bisa: white round face, black suit, yellow tie and cape. Sana: green jacket, ponytail, tablet. Bipin: black suit, green tie, glasses. Sam: yellow cap, white hoodie, backpack. Preserve original transparent brand-logo.png, small fixed top-right header, no repeated branding titles. Bright daylight, warm cream, mint, blue, gold. 1080x1920 delivery.

## Toolchain
- Blender: layered 2.5D / stylized 3D assets, bone constraints, inverse kinematics, shape keys, orthographic camera, soft lighting.
- Rhubarb Lip Sync: English audio to timed mouth cues (A-H, X). Use actual dialogue audio and transcript; do not approximate with random mouth oscillation.
- FFmpeg: audio normalization, final muxing, frame-rate and dimensions verification.
- eSpeak NG: offline scratch dialogue only. Production ElevenLabs voice stays unchanged.
- Python, Pillow, NumPy: compositing and tests.

## Acting requirements
Use planted feet, intentional weight shifts, relaxed shoulders, anticipation, follow-through, natural pauses, gaze targets (camera, partner, prop), asymmetric blinks, expression transitions and listening reactions. Distinct speakers must have separate mouth cues; idle listeners keep mouths closed. Bind props to hands, use IK for reaching, avoid repetitive bouncing. Preserve consistent silhouettes and outfits.

## Approval gates
1. Toolchain smoke test without secrets or publishing.
2. Build four reusable layered character rigs and facial shape library; no claim of premium assets until rendered.
3. Render a 10–15 second dialogue scene with real timed mouth cues, eye contact, hand/prop interaction and offline speech.
4. Compare actual rendered frames against approved reference; inspect feet, hand contacts, gaze, lip synchronization and logo safe area.
5. Obtain user approval before routing any scheduled episode to V8. Preserve publishing states, research, schedules and credentials. Do not repost old episodes automatically.

References: https://docs.blender.org/manual/en/4.5/animation/shape_keys/introduction.html ; https://docs.blender.org/manual/en/4.5/animation/constraints/tracking/ik_solver.html ; https://github.com/DanielSWolf/rhubarb-lip-sync .
