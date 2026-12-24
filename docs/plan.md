# Plan: Carbon works on its own

Updated 2026-12-24. Status: **design settled. The known bugs in section 8 are fixed, the frontend runs on Svelte, the automatic mode is not built yet**.

This is the only file for the plan, decisions and notes. [review.md](review.md) is kept as history and critiques the earlier plan.

## 1. Where we are

**Decided by the owner**

- Sending and receiving through the Gemini web tab is automatic, the owner only looks at the result.
- Carbon does every step.
- Uses the owner's own business account, with the risk understood.
- The tool must work with Blender.
- The frontend uses Svelte, with as few packages as possible and no UI library.
- The database stays MySQL in Docker as it is now, no switch to SQLite.

**Decided by Claude, as delegated on 2026-12-24** (can be changed at any time)

| Topic | Decision | Reason |
|---|---|---|
| Choosing the model in a new chat | The extension selects Carbon, then High thinking, and checks both before sending | Never rely on the default thinking level. The Gemini web default has not been confirmed |
| Workspace Studio | Dropped | No documentation found on choosing the model, and runs are capped |
| Blender or code first | Blender | Carbon only returns shapes in a fixed format and runs no commands, so it is a safer first test of the automation |
| The 4 ideas in section 9 | Do all 4 | The password scan is mandatory, the other 3 save turns or raise quality |
| Attaching a GitHub repo to the chat | Later | The attached copy does not update when files change, so Carbon could easily read old code |
| Starting limits | Code: 15 sends per run. Blender: 32 sends per run. 100,000 characters per prompt | Adjust using the measurements from step 2 in section 10 |

**Still to be measured:** whether Carbon High is clearly better than the regular model, and how many turns and how much quota it uses. That is step 2 in section 10.

## 2. Why

The Google Workspace (business) account has Carbon with High thinking on Gemini web, but the Workspace plan does not include Antigravity access, so only regular models are available there. The owner wants to use the Carbon access already paid for without buying another AI plan.

**Goals**

1. Give a task in one sentence, then get a result page with nothing to do in between.
2. Carbon does the work, checks it and keeps fixing when something fails.
3. Always know what happened, and be able to undo every file change made by the tool.
4. If the automation breaks, copy and paste still works as it does now.

**Not doing**

- Multiple accounts, proxies, sharing with others, parallel tasks, or queueing dozens of tasks overnight.
- Taking cookies out of the browser.
- Hiding the automation: no fake browser fingerprint, no imitation of human input, no captcha bypass.

**It is a failure if** the tool runs a command outside the allowlist, loses code that cannot be recovered, or keeps sending after a Google warning.

## 3. Accepted risks

- Sending automatically on Gemini web may violate Google's terms. The account may be limited or locked, along with Gmail and Drive.
- If Google changes the page, the connection can break.
- Every file Carbon reads is sent to Google.

**Way out:** pay for Antigravity for Workspace, or go back to copy and paste.

## 4. How to connect to Gemini

| Approach | Gains | Costs | Result |
|---|---|---|---|
| Owner clicks send | Lowest risk | Someone has to sit there | Trial only |
| Antigravity works, asks Carbon when stuck | Few sends | Most of the work is done by a regular model | Dropped |
| Proxy using cookies (web2api) | Ready-made | Exposes cookies, most likely loses High thinking | Dropped |
| Separate browser driven by the machine | Automatic | Easily blocked at sign-in | Dropped |
| Workspace Studio | Official | No visible model choice, few runs | Dropped |
| **Extension in the Chrome already in use** | Keeps Carbon High, cookies stay put | Depends on the Gemini page | **Chosen** |

```
Svelte UI        ⇄  FastAPI backend   ⇄  Chrome extension  ⇄  Gemini tab (Carbon, High)
tasks, results      read/edit files,     fill in, attach,
                    commands, Blender    send, read the reply
```

- **The backend** decides everything: what to send, when to stop, which commands may run.
- **The extension** is only a messenger: it takes one prompt with any images, sends it, and returns the reply or the reason it could not be sent.

## 5. One run

**Code**

1. Choose the folder and **Auto** mode (new, next to Ask and Edit), describe the task, click Start.
2. The extension opens a new chat, checks that it is the business account, selects Carbon and High thinking, checks again, then sends. If unsure, it stops.
3. The backend receives the JSON block and acts at once: reads files, edits files, runs allowed commands.
4. The results go back into the same chat. Repeat until done or a stop condition is met.
5. Show the result page and a desktop notification.

Carbon is told to choose a reasonable option and record its assumptions. If it still has to ask, the session stops and notifies the owner.

**Blender**

1. Describe the object. A concept image is optional: it is used only if the owner uploaded and approved one before clicking Start. A run never waits for a concept.
2. Carbon writes the shapes, Blender builds them and renders several views.
3. The extension sends the images to a **separate chat** for Carbon to score, so it does not favor its own work.
4. Carbon revises, Blender builds again.
5. Show the best version, with images of every version.

Stages move on automatically, in the order Blockout, Form, Detail, Material:

| Situation after scoring | What the tool does |
|---|---|
| Verdict is `pass` and the code checks report no errors | Go to the next stage. After Material, the run is done |
| 4 versions in this stage without passing, the best one has no code errors | Go to the next stage from the best version, and mark this stage "not passed" on the result page |
| 4 versions in this stage without passing, the best one still has code errors | Stop and show the best version |

Each version costs 2 sends, so 4 stages of at most 4 versions need up to 32 sends. JSON fixes and reminders also count towards the limit. "Best" is picked within the current stage, and a version not yet scored never beats a scored one.

Suited to hard-surface objects only. Characters and animals are better generated with Tripo or Hunyuan 3D, then imported for adjustment. Carbon gives the scores itself, so they are only a guide and the owner still has the final say.

**Conventions**

- A run lasts from sending a message until it stops. A further message is a new run, with a new turn count and its own result page. Resuming after a pause is still the same run.
- Each prompt is at most 100,000 characters, adjusted by real measurements. When it is too long, shorten in this order until it fits, and tell Carbon what was cut:
  1. History of older turns.
  2. File contents that were read, longest first.
  3. Command output, keeping the end.
- The request, rules and JSON format are never cut. If it still does not fit, the run pauses.

```
✔ Done: Fix login error                                  6 turns
Carbon: Expired tokens were not refreshed, fixed...
Assumption: kept the 30 minute token lifetime
3 files edited   [view diff]
Commands:  npm test ✔     npm run lint ✔
Changed by commands: src/login.ts   [restore from snapshot]
Skipped: npm install axios (not in the allowlist)
[Undo all]   [Send Carbon a message]
```

## 6. Safety on the machine

**Editing files:** automatic, only inside the project folder, with all existing guards kept.

- With git: before each run, save a snapshot in git that includes uncommitted changes and new files. It does not switch branches, does not commit to the branch and does not touch the working files. Files ignored by git are not in the snapshot.
- Without git: files are still edited, but no command runs automatically.

**Running commands**

- Each project has an allowlist of commands, empty by default.
- A command runs only if it **matches one line exactly**. Others are skipped, recorded in the result and reported to Carbon.
- An allowed command still runs code Carbon has just written, with the user's full permissions. This is not a sandbox.
- If Carbon edits a file that defines commands (`package.json`, `Makefile`, test configuration...), commands stop running automatically for that session.

**Undo all:** only for the run being viewed, in reverse order. Files changed since by something else are left alone and listed.

**Restoring from the snapshot:** for files the first step cannot restore, for example when an allowed command reformatted them. The result page lists the files that differ from the snapshot. The owner picks files, sees the diff and confirms, because the tool cannot tell a command's changes from the owner's own edits. It is never automatic.

Other effects of commands, such as database changes or packages installed, cannot be undone. The UI must say so.

## 7. When to stop

| Situation | What the tool does |
|---|---|
| Quota used up | Pause, with a resume button |
| Not on Carbon or not High thinking | Select again once, pause if that fails |
| Captcha, warning or sign-in request | Stop every session completely, only the owner can reopen them |
| Past the send limit in section 1 (adjustable) | Stop and show what there is |
| JSON present but broken, fix already requested twice | Stop |
| Refusal matching a known pattern | Remind it of the format once, stop if it still refuses |
| Reply not recognized as anything | Pause, **send nothing more** |
| The same command fails with the same exit code 3 times in a row | Stop |
| Unknown page layout, extension connection lost | Pause and switch to copy and paste |
| Not sure whether the prompt was sent | Pause, **do not send again** |
| Reply still not finished after 15 minutes (adjustable) | Pause, **do not send again**, keep the chat open so the reply can be collected later |
| Backend, Chrome or the machine stopped during a run | On the next start the run is paused, never resumed by itself. A command that was running counts as failed and is not rerun |

Only one session runs at a time, and a reply is fully handled before the next send. There is always a **Stop** button.

## 8. Bugs in the source

Fixed on 2026-12-24, with automatic tests in `backend/tests` except for `start.ps1`:

- [x] `reply_json.py` took the first `{`, so a sentence with `{...}` before the JSON block caused an error.
- [x] When Carbon refused to use the tool, it was asked to "fix the JSON", which was not the cause. It is now reminded of the format.
- [x] `tools/reading.py`: `src/**/*.ts` missed files directly in `src`, and `*.{ts,vue}` matched nothing.
- [x] `start.ps1`: if installing Python or npm packages failed partway, the next run skipped the install.
- [x] `progress.py`: a version not yet scored, or one from an earlier stage, could be picked as the best.

Open:

- [ ] Building and rendering have never run in a real Blender. This is part of step 2 in section 10.
- [ ] If needed: files that are not UTF-8 (such as Shift-JIS) cannot be read.

## 9. Further ideas

**Will do**

1. Scan for passwords and API keys in the content before sending. Must exist before any code is sent automatically (step 4).
2. Project notebook: structure, conventions, how to run tests, sent at the start of each task (step 6).
3. Gather related files into the first turn (step 6).
4. Carbon reviews its own changes in a new chat before reporting done (step 6).

**Later:** attaching a GitHub repo, sending images with coding tasks, ready-made task templates, turn statistics, working on a separate copy of the project, handing over to Antigravity when the quota runs out, cleaning up old images and 3D versions, a UI inside VS Code (separate design).

## 10. Order of work

1. ~~**Fix the bugs in section 8**, with tests.~~ Done.
2. **Try it by hand in the current UI.** Install Blender 4.5 LTS, make one chair, and do 3 real coding tasks with Carbon High. Record the number of turns, broken JSON, quota used, longest prompt the web accepts, longest reply time, samples of replies without JSON, and what the page looks like in a new chat.
   *Continue if:* at least 2 of the 3 coding tasks are finished, each in 15 turns or fewer, clearly better than the regular model; the chair can be built and improves after revisions. If one part fails, stop that part.
3. ~~**Move the frontend to Svelte**, keeping the same features and API.~~ Done, ahead of step 2 at the owner's request.
4. **Connect to Gemini.** Build the password scan first. Start with a Tampermonkey script that fills in the prompt and collects the reply, while the owner clicks send. If that works, build the extension, with a **Send automatically** button for each turn. Every stop condition related to the account must exist from this step. Copy and paste stays the default.
   *Continue if:* 20 turns in a row without a lost or mixed-up reply, and no warning on the account.
5. **Automatic runs for Blender**, with the stage rules in section 5. Comes before code because Carbon only returns shapes in a fixed format and runs no commands, and the source already has scoring.
6. **Automatic runs for code:** command allowlist, git snapshot and restore, result page, undo all, and ideas 2 to 4 in section 9.

## 11. Technical constraints

- **Backend:** FastAPI with MySQL. The project has no migration tool yet, so prefer new tables over new columns. Keep the `X-Studio-Client` header and listen only on `127.0.0.1`.
- **Frontend:** plain Svelte with Vite, no SvelteKit, Tabler, Bootstrap or Tailwind. Reuse the existing CSS, API client and 3D code. Write the routing by hand because there are only 4 pages.
- **Frontend packages:** `svelte`, `vite`, `@sveltejs/vite-plugin-svelte`, `typescript`, `svelte-check`, `three`, `@types/three`. `three` loads only when a model page is opened.
- **Extension:** Manifest V3, only Chrome on Windows for now. Requests access only to `gemini.google.com` and the backend, and does not read cookies. Must work while the Gemini tab is in the background. Code that recognizes the Gemini page stays in one place and does not depend on the display language.
- **Automatic tests** are required for stopping, stage changes, the command allowlist, undo and reading replies.

**Left to whoever builds it:** how the extension and backend communicate, the table structure, how to tell that Carbon has finished replying, the UI layout, and when to open a new chat because the old one is too long.
