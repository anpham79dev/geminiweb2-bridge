# AI 3D Studio - Final plan (v1.0)

Dec 18, 2026 · @An niige

AI 3D Studio is a personal tool that runs on your machine, turns requests in Vietnamese into GLB models, and puts quality ahead of build speed.

## Goals and scope

- The input is a prompt in Vietnamese. The output is a GLB file you have approved, together with renders and the version history.
- Single user, runs locally, no login needed.
- Quality is the first criterion. Build time is not a constraint.
- Which Gemini account to use is the project owner's decision; this plan does not address that part.
- Out of scope: multiple users, payments, public deployment, rigging and animation.

Four principles guide every design choice below:

1. Every correction step is based on real results: renders and measurements from Blender.
2. Check with code first; Gemini judges the subjective part afterwards.
3. An approved version is never overwritten; every change creates a new version.
4. Everything that depends on Gemini web has a manual paste fallback.

## Decisions made

The core is a Python process that drives the Gemini and Blender loop, while Vue is only the interface for viewing and approving.

| Item | Decision | Reason |
| --- | --- | --- |
| Backend | Python 3.11 or later, FastAPI, one process | Blender (bpy), the Gemini library and the control loop all live in Python |
| Frontend | Vue 3, TypeScript, Three.js | You already know it, and Three.js displays GLB directly |
| Shared data types | pydantic generates JSON Schema, which in turn generates TypeScript types | Scene JSON has a single source of truth |
| Data | SQLite plus files on disk, stored by version | No separate service needed |
| Gemini | The Gemini-API library as the primary, manual paste as the fallback, the official API through a personal key as a pluggable option | Can use the web account's models and still has a way out |
| Blender | One persistent session, taking commands over local RPC | No restart needed at every step |
| 3D hard-surface | Gemini generates scene JSON, Blender builds it | Verifiable, and runs no unknown code |
| 3D organic | Image-to-3D, then post-processing in Blender | Assembling blocks is not enough for characters or animals |
| Access | Bind 127.0.0.1, no login, with an internal api key | Unknown websites cannot call into the tool |
| Queue | A jobs table in SQLite, run with asyncio | Enough for one user |

The web2api server (the Sophomoresty version, pinned to one commit) is the alternative if you want to split Gemini out into its own process. The Chrome Extension is no longer in the plan.

## Overall architecture

The Vue interface talks to a single FastAPI process, and that process controls everything else.

```
Vue interface (Three.js GLB viewer, approval, version comparison)
   |  HTTP
   v
FastAPI, one process
   +-- API and state machine
   +-- Loop controller --> Gemini (Gemini-API or manual paste, official API optional)
   |                   --> Persistent Blender (local RPC: build, render, check)
   +-- Jobs queue -------> Image-to-3D (Tripo or a local model, organic objects only)
   |
   v
SQLite and files by version (concept, scene JSON, GLB, renders)
```

The loop controller is the core of the app. It calls Gemini, commands Blender, receives the results, then saves every version to SQLite and the file directory.

## The Gemini and Blender loop

The core of the app is a loop: Gemini proposes an operation, Blender performs it, and code checks the result before Gemini makes the next correction.

```
1. Package the state (request, scene, observations)
2. Gemini returns an action (one JSON operation)
3. Validate the schema (if invalid, request a fix)
4. Blender executes (renders and takes measurements)
5. Checks and critic (code checks, Gemini scores)
6. Checklist met?
     not met: repeat from step 1
     met: Wait for your approval (new version, images, report)
```

Each Gemini call carries the full state, consisting of the original request, the concept image, the current scene and the previous step's observations, and does not rely on the memory of a long chat.

### Tools Blender provides to the loop

| Tool | What it does |
| --- | --- |
| `apply_ops` | Performs structured operations from the allowlist: add block, resize, mirror, bevel, assign material |
| `inspect_scene` | Returns the object tree, dimensions, bounding box, polycount, floating or intersecting parts |
| `render` | Renders multiple angles in clay style, with an ID label on each part so Gemini can point to the exact place to fix |
| `snapshot` and `restore` | Save the state and return to it from before a step broke the scene |

### Deterministic checks and critic

- Code checks first: no floating parts, sensible size proportions, symmetry, watertight mesh, polycount within the threshold, UVs present.
- Gemini acts as a separate critic for the subjective part: does the scene resemble the concept, do the proportions look right. The critic is a call separate from the correction call.
- Each iteration saves the action, renders and diff for review and debugging.

### Stop conditions

1. The request's checklist is met.
2. The maximum number of iterations is used up (the specific value is still open, see the open decisions section).
3. The result makes no progress for several consecutive iterations, in which case return to the best snapshot and stop.
4. Gemini is blocked or fails, in which case switch to manual paste.

## Routing by object type

The object type decides the build path: hard-surface objects go through scene JSON, organic ones go through image-to-3D, and both pass through Blender for finishing.

| Type | Examples | Build path | Blender's role | Limits |
| --- | --- | --- | --- | --- |
| Hard-surface object | chairs, tables, houses, low-poly props | Gemini generates scene JSON, Blender builds it, the loop self-corrects | Builds the entire model | Assembled from blocks, so soft detail is hard to achieve |
| Organic | characters, animals, trees | Concept image, then image-to-3D | Post-processing: normalize scale, clean up mesh, reduce polys, UV, materials | The loop can only make coarse corrections |
| Hybrid | a character holding an object | The body takes the organic path, accessories take the hard-surface path | Combines them in the same scene | Needs a shared scale convention |

Scene JSON contains only operations from the allowlist, for example add primitive, resize, position, mirror, bevel, assign material. Arbitrary bpy code written by Gemini is only an advanced mode, run in a sandbox (see the security section).

### The image-to-3D branch, depending on your machine

- With a discrete GPU with about 12GB VRAM or more: run Hunyuan3D-2 (minimum about 12GB) or TRELLIS (about 16GB for image-to-3D) locally. Free and not dependent on an external service.
- Without a GPU: use Tripo through its API (reference price about 0.10 USD per generation through a reseller), or `ManualUploadProvider`: create the model on the Tripo or Hunyuan 3D website, then upload the GLB file to the app.
- The VRAM figures, prices and free quotas come from an earlier lookup and need to be rechecked before deciding.

## Workflow, states and data

Each project goes through eight main states and stops at two gates to wait for your approval.

```
Draft -> Generate concept -> [Approve concept] -> Generate model
      -> Post-process -> [Approve model] -> Export GLB -> Completed

Secondary states, applicable to every step:
  revision_requested, failed and retrying, cancelled
```

The state names in code are `draft`, `concept_generating`, `waiting_concept_approval`, `model_generating`, `model_processing`, `waiting_model_approval`, `exporting`, `completed`. Each approval is tied to a specific version of the asset, so approving an old version does not affect the new one.

### Stored data

| Table | Main contents |
| --- | --- |
| `projects` | Name, original prompt, object type, current state |
| `assets` | Concept, scene JSON, GLB, renders, check reports |
| `asset_versions` | Versions of each asset, file path, content hash, immutable once approved |
| `approvals` | Approval decisions or revision requests, tied to a specific `asset_version` |
| `jobs` | Background jobs, status, number of attempts, errors |
| `loop_steps` | Each step of the loop: JSON action, renders, check results, diff |

Files are stored on disk by project directory and named by version. An approved version is never overwritten.

## Security and safety

The app holds Google account cookies and runs AI-generated data, so the following six items are mandatory before use.

| Item | How |
| --- | --- |
| Network | Bind 127.0.0.1 and set an internal api key. CORS allows only the Vue interface's origin, so unknown websites cannot call into localhost |
| Cookies | A separate file outside the git directory, permission 600, listed in .gitignore, never pasted into chat |
| External libraries | Pin a specific version or commit. Do not install the `browser-cookie3` extra; pass cookies in yourself |
| AI-generated code | By default, run only scene JSON through the operation allowlist. Raw bpy runs in a container with no network, a restricted directory and a timeout, and you read it before it runs |
| Account | Use a secondary account first. On a verification request or a block, switch to manual paste automatically; do not try to force it |
| Images from URLs | Do not let the server download images from arbitrary URLs. Accept only files you upload |

### Assessment of the three repos reviewed

| Repo | Form | Result | Use in this plan |
| --- | --- | --- | --- |
| [HanaokaYuzu/Gemini-API](https://github.com/HanaokaYuzu/Gemini-API) | Python library (`gemini-webapi`) | No malicious code found. Calls only Google domains, caches cookies in the temp directory | Primary Gemini layer, version pinned |
| [Sophomoresty/gemini-web2api](https://github.com/Sophomoresty/gemini-web2api) | OpenAI-compatible server, one main file | No malicious code found. By default binds 0.0.0.0, api\_keys is empty, CORS allows every origin | Alternative; host and api\_keys must be set |
| [javedhamzabwn/gemini-web2api](https://github.com/javedhamzabwn/gemini-web2api) | Server, dashboard, extension, Cloudflare Worker | No malicious code found, but the admin endpoints are unauthenticated and `/api/stats` returns the API keys of every account | Do not use, do not deploy the Worker |

This is a check at the level of reading code and grep, not a guarantee. In the javedhamzabwn version, `server.py`, `tools.py` and `gemini.py` have not been read line by line. The repos may change after 2026-12-18.

## Phase 0 and the implementation phases

Phase 0 measures the uncertain points before the app is written, and decides the direction for the later phases.

| # | Experiment | How to measure | Passes when |
| --- | --- | --- | --- |
| 1 | Headless Blender builds a scene from hand-written scene JSON, no AI yet | Export GLB, open it with Three.js | The GLB has the right dimensions, opens, and renders are produced |
| 2 | Manually paste a prompt into Gemini web and get scene JSON back | Try many different requests | The rate of schema-valid JSON reaches the threshold you set |
| 3 | Call Gemini-API from Python | Send many times in a row | Stable, not blocked or asked for verification |
| 4 | Input renders through Gemini-API | Send images, ask Gemini to describe them and point out errors | Describes the image content correctly in most attempts |
| 5 | Sample loop for one hard-surface object | Run several consecutive iterations | The result after the loop is better than the first iteration according to the checklist |
| 6 | Image-to-3D for one organic object (Tripo, local or manual GLB upload) | Open the GLB, try post-processing it in Blender | The GLB is good enough for further post-processing |
| 7 | Raw bpy in a sandbox (only if you want the advanced mode) | Run a script in a container with no network | Does not write outside the allowed directory, has a timeout |

You set the specific pass thresholds before measuring; the plan does not set numbers for you.

### The phases

```
Phase 0: Spike
  [Gate 1: choose the Gemini path and settle the GPU branch]
Phase 1: Blender core and scene JSON
Phase 2: Gemini loop
  [Gate 2: the sample scene set meets the checklist]
Phase 3: Interface and approval
Phase 4: Organic path
  [Gate 3: both object types produce passing GLBs]
Phase 5: Finishing
```

The plan sets no time milestones. Each phase ends when it passes its gate, and if it does not pass, go back and fix that phase before moving on.

## Risks, open decisions and completion criteria

The biggest risk is the connection to Gemini web, because it depends on a protocol that Google can change at any time. The levels below are the plan's estimates.

| Risk | Level | Mitigation |
| --- | --- | --- |
| Google changes the protocol and the Gemini library breaks | High | Manual paste as the fallback, plug in the official API, pin versions |
| Image input through Gemini is unstable | High for the visual loop | Measure in Phase 0, fall back to text reports |
| The account is limited or blocked for making many calls | Medium | Secondary account, cap on loop iterations, stop when blocked |
| Gemini returns invalid JSON | Medium | Validate the schema, request fixes with a limited number of attempts |
| The loop oscillates and does not converge | Medium | Detect stalls, return to the best snapshot |
| Assembled blocks do not look good enough | Medium | Route to image-to-3D, set the right expectations |
| Raw bpy causes harm | Low if the default is kept | Sandbox, not used by default |

### Open decisions

- [ ] Whether the machine has a discrete GPU and how much VRAM. This chooses between the local image-to-3D branch and Tripo.
- [ ] Which Gemini account to use. The project owner handles this part.
- [ ] Whether image input through the Gemini-API library is stable enough for a visual loop. Measure in Phase 0.
- [ ] Whether to plug in the official API through a personal key as a fallback.
- [ ] The cap on loop iterations and on Gemini calls per product.

### Completion criteria

1. From a hard-surface prompt, the app produces a GLB that opens in Three.js and passes the deterministic checks without manual fixes.
2. The loop stops by itself on the right conditions and can return to a snapshot.
3. Approved versions are not overwritten and the history can be reviewed.
4. When Gemini fails, the app switches to manual paste without losing state.
5. Rerunning the sample scene set gives results that meet the checklist.

## References

The source code of the three repos below was downloaded and read on 2026-12-18. The figures for Tripo pricing, VRAM and free quotas come from an earlier lookup in the same project and have not been reopened for confirmation, so they are for reference only.

- [HanaokaYuzu/Gemini-API](https://github.com/HanaokaYuzu/Gemini-API)
- [Sophomoresty/gemini-web2api](https://github.com/Sophomoresty/gemini-web2api)
- [javedhamzabwn/gemini-web2api](https://github.com/javedhamzabwn/gemini-web2api)
- Plan v0.1 written by the project owner (`ai-3d-studio-plan.md`), the basis for the states and phases.
