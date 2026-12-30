# Meshy for Antigravity

Generate 3D models with [Meshy](https://www.meshy.ai) from Antigravity: text or image to 3D, texturing, remeshing, rigging and animation, reference image generation, and download as GLB, FBX, OBJ, USDZ, STL, 3MF or BLEND.

The plugin connects to Meshy's hosted MCP server (`https://mcp.meshy.ai/mcp`) and bundles the `meshy` skill, which plans each job, shows the credit cost and waits for your confirmation before any paid step.

## Requirements

- A Meshy account, on any plan. Your plan decides which options and downloads you get. No API key is needed.
- Antigravity App or Antigravity CLI. No Node.js or local install is needed.
- Meshy credits. Generation spends them.

## Setup

1. Install the plugin.
2. Open **Plugins → Installed → Meshy** and sign in. In the CLI, run `/plugin`, expand **meshy** under Installed, and choose **Sign in**. Older versions of the app call Plugins **Customizations**. Antigravity opens Meshy in your browser, where you sign in and allow access.
3. Ask: "What's my Meshy credit balance?"

**Updating from 0.1:** sign in once, as in step 2. The plugin no longer uses the API key you saved. If you made the key only for this plugin, delete it in the [Developer Console](https://www.meshy.ai/developers/keys).

To keep using an API key, add the server yourself instead of this plugin: see [Connect with an API key](https://docs.meshy.ai/en/api/remote-mcp).

## Try it

- Turn this reference image into a textured 3D model and download it as GLB.
- Generate a low-poly treasure chest for my game and export it as FBX.
- Make a concept image of a sci-fi helmet, then turn it into a 3D model.

## Costs and approvals

Before any paid step the skill shows the tools, models and credits involved and waits for an explicit yes. Reads (`get_balance`, `get_account`, `get_task`, `list_tasks`, `list_animations`) and uploads are free. `download_model` spends no credits, but each download counts toward your plan's monthly download limit where it has one.

The skill quotes the prices `get_balance` returns: geometry by model, texturing by model and resolution, and the other tools such as remeshing, rigging and animation. For anything that has no listed price it says so. No tool reports the credits a finished task used, so the skill repeats the price you agreed to. Full price list: https://docs.meshy.ai/en/api/pricing

To send a local image or save a model, the agent runs `curl`. Antigravity asks you to approve each command unless you allow it.

## Troubleshooting

- **401, or the Meshy tools don't appear**: you aren't signed in, or the sign-in expired. Sign in again under Plugins → Installed → Meshy, then start a new chat.
- **Your plan doesn't cover a request or a download**: Meshy decides this for each request. `get_account` shows the options your plan allows. Saving a file may need a paid plan or extra downloads.
- **429**: too many requests at once. Wait and retry. See [Rate limits](https://docs.meshy.ai/en/api/rate-limits).
- **Task still running**: ask the agent to keep polling the same task instead of starting a new one.
- **RESOURCE_EXHAUSTED (code 429) from the model**: that is Antigravity's own model quota, not Meshy. Your Meshy task keeps running. When the quota resets, ask the agent to check the task and download it.
- **FBX arrives as a .zip**: the zip holds the FBX file and its texture images. Keep them together.

## Data and privacy

Prompts, images and models you send are processed by Meshy under the [Privacy Policy](https://www.meshy.ai/privacy-policy) and [Terms](https://www.meshy.ai/terms-of-use). A local image goes only to Meshy: the agent uploads it to Meshy's own storage with `create_upload`, never to another host. Antigravity stores the sign-in on your computer. To disconnect it, open your Meshy account settings, go to **Authorized Apps** and click **Revoke**.

## Support

- Docs: https://docs.meshy.ai/en/api/ai
- Discord: https://discord.gg/meshy
