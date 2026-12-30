# Changelog

## [0.2.0] - Unreleased

### Changed

- The plugin signs in to Meshy in the browser instead of asking for an API key. It works with a
  Meshy account on any plan; creating a key took a Pro plan or higher. After updating from 0.1,
  sign in once: the saved API key is no longer used.
- The plugin is on as soon as it is installed. The setup dialog for the key is gone.

## [0.1.1] - Unreleased

### Fixed

- The skill no longer recommends `meshy-6-lite`, which the hosted server's create tools don't accept.
- The skill quotes `get_balance`'s prices by geometry model and by texture resolution, `meshy-t2.5`
  and 8K among them, instead of calling them unlisted.
- The README and the setup dialog say what the plugin needs: a Meshy API key, which takes a Meshy
  Pro plan or higher to create.

### Added

- The skill covers remeshing, rigging, animation, motion from a video, and a model from 2 to 4
  pictures. It rigs a character only after `check_rigging` finds it riggable, and passes its
  height. It uses the walking and running animations that come with a rig, puts several actions in
  one file with a named clip for each, and says which models `remesh_model` refuses.
- A check in CI that every tool, parameter and model id the skill writes as code is in the hosted
  server's tool list, saved in `.github/hosted-tools.json`.

### Changed

- The skill chooses models from the guide in the hosted server's own tool descriptions, which
  follows new models. `references/models.md` is removed.
- The skill waits for a task inside `get_task` (`wait_seconds`) instead of polling, and after a
  timeout repeats the call with the same `request_id`, which makes at most one task.

## [0.1.0] - 2026-11-11

### Added

- First release of the Meshy plugin for Antigravity. It connects to Meshy's hosted MCP server
  (`https://mcp.meshy.ai/mcp`) with a Meshy API key, which Antigravity's setup dialog asks for when
  the plugin is turned on. The key needs a paid Meshy plan and must not be restricted to an IP
  allowlist. Nothing is installed locally, and Node.js is not needed.
- Tools from the hosted server: text to 3D (preview and refine), image to 3D, texturing a model
  the user already has, text to image, task status and task lists, model download as GLB, FBX,
  OBJ or USDZ, credit balance, and image uploads. The three tools that only work inside ChatGPT
  (`open_meshy_studio`, `show_model`, `app_image_to_3d`) are turned off.
- The `meshy` skill. It asks what the model is for before choosing models, and before any paid
  step it shows the tools, models and credits and waits for a yes. Prices come from `get_balance`;
  when a model or option isn't listed there, it says so. It makes a concept image first when the
  user wants a specific look, sends local images only to Meshy (through `create_upload`), writes
  a fresh `request_id` for each generation, and checks the task list before retrying a timed-out
  task, so nothing is charged twice. It says when an FBX download is a zip with its textures.
  `references/models.md` pairs geometry and texture models by project.
