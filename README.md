# H3 SelfLift Scene Extender · Scene Studio (experimental 0.2.0)

Independent ComfyUI extension, inspired by the visual organization of LongForge's `10 · Project & Scenes`. This is not a LongForge fork or a replacement for its persistent engine. It uses `SelfLiftH3Sampler` and `CodecOPSDRef2VAEncode` with ComfyUI graph expansion. No changes to other installed extensions or startup scripts. No model weights included.

## Installation

1. Replace the old `ComfyUI/custom_nodes/ComfyUI-H3-SceneExtender/` folder with this folder (containing `__init__.py`, `scene_nodes.py`, `web/` and `workflows/`). Do not install two copies of Scene Extender at once. Restart ComfyUI and hard refresh the browser (Ctrl+F5).
2. Keep the existing dependencies: CodecOPSDRef2VAEncode, CodecOPSDLoRA, SelfLiftH3Sampler, MiniMaxH3MemoryEfficientSageAttentionPatch (KJNodes), BlockSparseAttention (ComfyUI), VHS_VideoCombine (VideoHelperSuite), H3 VAEs and encoder, and a ComfyUI build supporting GraphBuilder, rawLink and addDOMWidget. Optional RefMod requires MiniMaxH3RefModApply. No new pip requirements.
3. Load `workflows/H3_SelfLift_Scene_Extender.json` (or the separately provided v2 JSON). Check model, LoRA, VAE and upscaler filenames. Bypass external LoRA if already merged in checkpoint. The upscaler must be in the location recognized by SelfLift (normally `models/latent_upscale_models`).

## Studio

- Project name: workflow label, saved in the workflow. Not a disk-backed project.
- Scene cards: add (up to 8), duplicate, move up/down, delete, select. Edit name, duration (1–15 seconds), and multiline prompt. Data and selection serialize via native widgets. The original `seconds | prompt` format still loads; JSON records may include `name`, `seconds`, `prompt` (missing seconds defaults to 5). Save the ComfyUI workflow to retain edits.
- ALL SCENES: generates all listed scenes and joins them.
- THROUGH SELECTED: generates scenes 1 through selected and joins them.
- SELECTED CLIP: returns only the selected scene, using preceding scenes for reference when continuity is enabled. Earlier scenes may execute again; cache reuse is not guaranteed. These modes do not resume a saved project or edit a previously rendered film.
- The three studio buttons set the run mode; press ComfyUI Run to execute. VHS exports the resulting film/clip at 24 FPS. The duration display is an estimate of the H3 frame grid and overlap, not a measured export.
- `steps=6`, `transition_step=4`, `lowres_scale=0.4` means four low-resolution steps and two high-resolution steps. Euler/simple remain fixed. `project_name` does not affect the export filename; use VHS filename prefix for that.

## Limitations

- `last_frame` uses a picture reference, not a protected first frame; visible cuts are possible. `tail_video_audio` uses previous tail video/audio as references (experimental). `none` is independent. First scene has no external input. Overlap crossfades and shortens the result.
- No persistent timeline, GENERATE NEXT/REGENERATE SELECTED in the LongForge sense, saved takes, history, recovery, preview thumbnails, Before, Bridge, Seam Lab, protected latent continuation or in-place append to MP4. The studio intentionally exposes only implemented modes.
- The decoded film is joined in CPU RAM; maximum 8 scenes and a conservative 450 million frame-pixels budget (about 5.4 GB of float32 RGB output alone, excluding intermediates). Start at 768×448 with two short scenes. Duration rounds upward to the H3 17n+5 grid after rounding seconds to frames.
- Tested: Python syntax and CPU tests for parsing, synthetic AV, graph expansion with mock nodes, selection and run modes; JS syntax and workflow link consistency. Not tested in a running ComfyUI browser or GPU, and CodecOPSD/RefMod APIs must match the user's installed version.

## References

- LongForge v8.0 supplied by the user (visual organization reference): https://github.com/AIBOB1199/ComfyUI-H3-LongForge-NodePack
- SelfLift: https://github.com/facok/comfyui-SelfLift
- ComfyUI graph expansion: https://docs.comfy.org/custom-nodes/backend/expansion


## v2.1 RefMods
Added native LongForgeH3RefModsLoader to workflow and corrected RefMod Apply node selection for LongForge v8.0. Select your own saved RefMods. All slots default to (none). No GPU verification.
