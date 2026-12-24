# Gemini Bridge

Turns Gemini web into a coding agent on your machine: you give it a task, Gemini reads the code and proposes changes, and the tool edits files or runs commands only after you approve. There is also a Blender mode for building 3D models.

The tool talks to Gemini by copy and paste. It uses no cookies or API keys.

## Running

Requires Docker Desktop, Python 3.11 or later and Node 22 or later.

1. Copy `.env.example` to `.env` and change the passwords.
2. Run `powershell -ExecutionPolicy Bypass -File start.ps1`
3. Open http://127.0.0.1:8787

The script reinstalls packages by itself when the dependency files change. After editing the frontend, run it again with `-Rebuild`. For development: run the backend as above, then `npm run dev` in `frontend` and open http://127.0.0.1:5180.

Tests: run `.venv\Scripts\python -m unittest` in `backend`. They do not need MySQL or Blender.

## Coding agent

1. Enter the project folder, choose **Ask** (read-only) or **Edit** mode, then describe the task.
2. Copy the prompt, paste it into Gemini, then paste the returned JSON into the tool.
3. Reading and searching files runs immediately. Editing files and running commands wait for your approval.
4. When nothing is left to approve, the tool writes the next prompt with the results included. Repeat until done.

If the Gemini chat gets too long, open a new one and tick "I opened a new Gemini chat" to resend the full context.

### Safety

- The file tools only read and write inside the project folder, and never open `.env`, secret keys or `.git`.
- A file is not overwritten if it changed after the diff was created. Applied changes can be undone.
- **Approved commands run with your full permissions** and are not confined to the project folder. Read them carefully before you click run.
- The contents of files Gemini reads are included in the prompt you send to Google.

## Blender mode

Requires Blender 4.5 LTS. The model-building part has not been tested with a real Blender yet.

1. Create a project. Copy the image prompt, upload the concept and approve it, or skip this step.
2. **First turn:** copy the prompt, drag the concept into Gemini, paste the JSON back.
3. **Score:** open a new Gemini chat, send the prompt and renders, paste the score back.
4. **Revision:** send the prompt with the renders. Lock the parts that are finished.
5. Change stage when the current version is good enough: Blockout, Form, Detail, Material.
6. Approve the version and download the GLB.

For organic objects, create a GLB in Tripo or Hunyuan 3D, then upload it for Blender to normalize.

## Structure

| Path                       | Contents                                                             |
| -------------------------- | -------------------------------------------------------------------- |
| `backend/app/api`          | Routes, input and output data, error codes, localhost protection     |
| `backend/app/agent`        | Coding agent: sessions, prompts, approval, file and command tools    |
| `backend/app/services`     | Blender mode logic: projects, uploads, iteration loop, reply parsing |
| `backend/app/domain`       | Scene JSON and Gemini replies, the single source of truth            |
| `backend/app/prompts`      | The prompts. If you change `domain`, also change `scene_format.py`   |
| `backend/app/worker`       | Queue, Blender calls, scoring, image compositing                     |
| `backend/app/database`     | MySQL connection and tables                                          |
| `backend/tests`            | Automatic tests                                                      |
| `blender/studio/geometry`  | Mesh generation, independent of Blender                              |
| `blender/studio/building`  | Scene building, modifiers, materials, GLB import and export          |
| `blender/studio/checks`    | Checks for size, floating parts, open meshes, symmetry               |
| `blender/studio/rendering` | Cameras, lighting, view angles, labels                               |
| `frontend/src/state`       | Shared state and actions, as Svelte classes                          |
| `frontend/src/components`  | UI, split into agent, project, Gemini, model                         |
| `frontend/src/three`       | GLB viewer                                                           |
| `frontend/src/router.svelte.ts` | Hash routing for the 4 pages                                    |
| `data/projects`            | Files of each version. Existing versions are never overwritten       |

Tables are created automatically on first run. To change the columns of an existing table you must write the `ALTER TABLE` yourself, because the project has no migration tool yet.
