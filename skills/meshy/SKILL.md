---
name: meshy
description: Generates 3D models and reference images with Meshy (text to 3D, image to 3D, texturing, remeshing, rigging and animation) with explicit credit-cost confirmation, then downloads GLB, FBX, OBJ, USDZ, STL, 3MF or BLEND files. Use when the user asks to create, texture, rig, animate or export a 3D model with Meshy.
---

# Meshy for Antigravity

Use only this plugin's `meshy` MCP connection. Every generation spends the user's Meshy credits, so plan first, show the cost, and wait for an explicit yes before any paid call.

## Steps

1. **Ask what the model is for** (game asset, hero render, print, AR) if the user has not said. Then choose the geometry and texture models from "Choose models by project" in the descriptions of `image_to_3d` and `text_to_3d_preview`. Use only model values that the tool you will call lists (`multi_image_to_3d` takes fewer), never one from memory.
2. **Plan and confirm.** Call `get_balance` for the balance and the live prices: `prices.geometry` by geometry model, `prices.texture` by texture model and resolution, `prices.geometry_resolution` for Ultra geometry, and `other_prices` for the other tools. Its text says how they add up. `multi_image_to_3d` costs what `image_to_3d` costs for the same model and texture. A picture model's price is in the description of `text_to_image` or `image_to_image`. Quote only these numbers; if something has no price there, say so instead of guessing. Name each paid tool, its model and its credits, and wait for the user's explicit agreement. A change of model, parameters or quantity needs a new confirmation.
3. **Worded prompts go image-first** when the user wants a specific look: `text_to_image`, show the result, and only after they accept it call `image_to_3d` with that image. Call `text_to_3d_preview` directly when the user asks to skip the image.
4. **Generate.** `text_to_3d_preview` then `text_to_3d_refine`; `image_to_3d` for one picture; `multi_image_to_3d` for 2 to 4 pictures of the same object, the front first; or `texture_model` for a model the user already has.
5. **Wait and deliver.** Call `get_task` with `wait_seconds` 45 until the task finishes. If it fails, report the task id and its error without calling `download_model`. If it succeeds and produced a downloadable model, call `download_model` in the format the user asked for and save it where they said. A download can be a zip, such as an FBX with its texture images; say so, and name the files inside. Report the task id. No tool reports the credits a finished task used, so for cost repeat the price the user agreed to, or say it wasn't listed.

## Characters and face counts

- **Rig**: make a humanoid with `pose_mode` `t-pose`. Call `check_rigging` and read its answer with `get_task`. Only if it is `riggable`, call `rig_model` with its `animation_type`; otherwise tell the user its `reasons`.
- **Height**: always pass `height_meters` to `rig_model`, even though the parameter's text says to leave it out: the user's height, else a believable one (about 1.7 for an adult), and say you assumed it. Without it the character keeps the model's own size.
- **Walk and run**: a rig already includes both, as separate files: `download_model` with `animation` `walking` or `running`. Use `animate_model` for other actions, or when the user wants them in one file.
- **Several actions**: pass 1 to 10 different `action_ids` in one `animate_model` call. The result is one file with a separately named clip for each action, not one joined clip as the tool's text says. Each action is charged.
- **Motion from a video**: `video_to_motion` needs a public `video_url`; `create_upload` takes no video.
- **Remesh**: `remesh_model` takes a model whose `remeshable` is true in `get_task`. It refuses Meshy T3 models (`meshy-smart-topology-latest` makes one today) and other native quad meshes; for another face count or several detail levels of those, generate each with its own `target_polycount`.

## Rules

- `request_id`: write a new random version-4 UUID yourself for every new generation, without running a command for it, and never a pattern such as `a1b2c3d4-e5f6-…` or one used before. One id makes at most one task in 30 days: a repeated id answers with the earlier task.
- After a timeout or network error, repeat the same call with the same arguments and the same `request_id`; a new id can start and charge a second task. If you no longer have the id, check `list_tasks` before creating again.
- The user signs in to Meshy in their browser. If the Meshy tools are missing or a call fails with a sign-in error, ask them to sign in under Plugins → Installed → Meshy (in the CLI: `/plugin`), then start a new chat. Never ask for an API key or a password.
- A local image is a workspace file. Send it only to Meshy: call `create_upload` (purpose `image`, its format and exact size in bytes), PUT the file once to `upload_url` with exactly `upload_headers`, then pass `upload_id` as `image_upload_id` (`image_upload_ids` for several pictures, `texture_image_upload_id` for a texture). Never put a user's file on any other host to get a URL, and don't use `image_file`, which only works in ChatGPT.
- Keep Antigravity's default Ask permission for Meshy tools.
- Download links expire; fetch a fresh one with `download_model` when a link fails.
