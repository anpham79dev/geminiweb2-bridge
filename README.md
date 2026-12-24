# Gemini Bridge

Turns Gemini web into a coding agent on your machine. In **Auto** mode you give it a task, Gemini reads the code, edits files, runs the commands you allowed, checks its own work, and you look at the result. In **Edit** mode you approve every change and command. There is also a Blender mode for building 3D models.

The tool talks to Gemini through a Chrome extension in the browser where you are signed in, or by copy and paste. It never reads cookies and needs no API key.

Sending automatically on Gemini web may violate Google's terms, and the account may be limited or locked.

## Running

Requires Docker Desktop, Python 3.11 or later and Node 22 or later.

1. Copy `.env.example` to `.env` and change the passwords.
2. Run `powershell -ExecutionPolicy Bypass -File start.ps1`
3. Open http://127.0.0.1:8787

The script reinstalls packages by itself when the dependency files change. After editing the frontend, run it again with `-Rebuild`. For development: run the backend as above, then `npm run dev` in `frontend` and open http://127.0.0.1:5180.

Tests: run `.venv\Scripts\python -m unittest discover -s tests -t .` in `backend`. They use a separate database named `gemini_bridge_test`. Tests that need MySQL are skipped when it is not running.

## Coding agent

### Installing the extension

Needed for Auto mode only.

1. Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and choose the `extension` folder.
2. Open https://gemini.google.com in a tab with the account you want to use.
3. Click the Gemini Bridge icon, click **Use the account of the open Gemini tab**, check the email, then switch on **Send and receive automatically**.

The extension only has access to `gemini.google.com` and the backend on this machine. The email stays in the browser. After updating the source, click reload on the extension's card.

### Auto mode

1. Enter the project folder, choose **Auto** and describe the task.
2. List the commands that may run without asking, for example `npm test`. Only exact matches run, all others are skipped.
3. Click **Start**. The extension opens a Gemini window of its own, selects Carbon with High thinking and works there. You can use other windows meanwhile, but do not type in that one.
4. Look at the result: summary, changed files with diffs, commands. You can undo everything, or put single files back.

When the work is done, Gemini reviews the changes once more in a new chat. A run sends at most 15 messages, and only one run works at a time.

The run pauses or stops when something is unclear: another account or model, quota used up, unknown page, broken replies, the same command failing 3 times, or no certainty whether a message was sent. A message is never sent again without your click. After a captcha or a sign-in request, all runs are locked until you unlock them. While paused, copy and paste still works.

### Ask and Edit mode

1. Enter the project folder, choose **Ask** (read-only) or **Edit** mode, then describe the task.
2. Copy the prompt, paste it into Gemini, then paste the returned JSON into the tool.
3. Reading and searching files runs immediately. Editing files and running commands wait for your approval.
4. When nothing is left to approve, the tool writes the next prompt with the results included. Repeat until done.

If the Gemini chat gets too long, open a new one and tick "I opened a new Gemini chat" to resend the full context.

### Safety

- The file tools only read and write inside the project folder, and never open `.env`, secret keys or `.git`.
- A file is not overwritten if it changed after the diff was created. Applied changes can be undone.
- Passwords and keys that are recognized are replaced with `[SECRET REMOVED]` before anything is sent. This cannot catch every secret.
- Before an automatic run, git projects get a snapshot, without touching branches or commits. In projects without git no command runs automatically.
- **Approved and allowed commands run with your full permissions** and are not confined to the project folder. Read them carefully before you click run or add them to the list.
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
| `backend/app/auto`         | Automatic runs: messages, steps, allowed commands, snapshot, results |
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
| `extension/lib`            | Extension: takes messages, opens the chat, sends, waits for replies  |
| `extension/page`           | Everything that depends on how the Gemini page is built              |
| `frontend/src/state`       | Shared state and actions, as Svelte classes                          |
| `frontend/src/components`  | UI, split into agent, project, Gemini, model                         |
| `frontend/src/three`       | GLB viewer                                                           |
| `frontend/src/router.svelte.ts` | Hash routing for the 4 pages                                    |
| `data/projects`            | Files of each version. Existing versions are never overwritten       |

Tables are created automatically on first run. To change the columns of an existing table you must write the `ALTER TABLE` yourself, because the project has no migration tool yet.
