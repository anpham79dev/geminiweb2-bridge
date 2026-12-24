# Critique and weaknesses of AI 3D Studio

Dated 2026-12-18. Kept as history: it critiques [plan v1.0](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md), which the current [plan.md](plan.md) replaces.

## Conclusion

The idea is feasible, but it has not been shown to be worth doing. The most laborious part (the Gemini and Blender loop) is not the part that determines quality, while quality is the plan's first criterion.

The strongest reason to build the app is **hard-surface objects with exact dimensions, editable part by part and rebuildable from JSON**. If you do not need those things, using Tripo and then adjusting in Blender is enough.

The three approaches in section 7 should be compared before writing the app.

## 1. Critique of the idea itself

### 1.1. Effort is misplaced relative to the goal

- Hard-surface objects: the quality ceiling is set by the operation set. The loop can fix errors such as wrong proportions or floating parts, but it does not turn block assembly into a beautiful model. The plan also notes this limit at [line 106](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md?plain=1#L106).
- Organic: quality is determined mainly by Tripo or Hunyuan. The app only cleans up the mesh, normalizes scale and stores versions. The plan says the loop "can only make coarse corrections" at [line 107](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md?plain=1#L107).

### 1.2. Not yet compared with cheaper options

The app has only one user, so it has to beat:

- Creating the model on the Tripo website, then adjusting it by hand in Blender.
- Letting an AI agent control Blender through an existing MCP server.

The plan does not mention these two approaches, and has no experiment comparing against them.

### 1.3. Gemini both does the work and grades it

The critic is a separate call, but it is still Gemini. If it misreads the shapes in the renders, both the correction step and the scoring step can be wrong in the same direction. The loop then converges on a wrong result while the score stays high.

### 1.4. The concept image may be an unreachable target

AI-drawn images often have soft detail, decorative patterns and inconsistent perspective, things the block operation set cannot build. A critic comparing against that image will always find something missing, and the loop will run until it uses up its iterations.

## 2. Weaknesses of the loop

| # | Weakness | Consequence | Fix |
| --- | --- | --- | --- |
| 1 | It is unclear whether the source of truth is the scene JSON ([line 34](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md?plain=1#L34)) or the gradually modified Blender scene ([line 67](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md?plain=1#L67)) | JSON and scene diverge, hard to restore and hard to rebuild | JSON is the original, operations edit only the JSON, Blender rebuilds from the JSON |
| 2 | The checklist has no origin | No way to know when it is "met" | Generate a checklist for each object, which you approve together with the concept |
| 3 | There is no scoring formula | "No progress" and "best snapshot" cannot be computed | Score = errors detected by code + critic score, with severe errors rejected outright |
| 4 | Only one operation per turn | Too many calls, easy to hit account limits | The first turn generates the whole scene, later turns make corrections in groups |
| 5 | The operation set is too small | Models look like stacked blocks | Add boolean, array, extrude profile, lathe, tube along a curve, subdivision |
| 6 | The critic sees only clay images | Wrong colors and wrong materials go undetected | Also render a set of images with materials |
| 7 | The check rules apply to every object alike | False errors: asymmetric objects, intentionally open meshes, blocks deliberately embedded in each other | Toggle each rule and declare the pairs allowed to intersect in the checklist |
| 8 | Fixing one place can break another | Results oscillate | Lock the parts that already pass, rerun every check after each turn |

A cost example: 10 iterations, each with one correction call and one critic call, is 20 calls for a single object. This figure does not yet include the concept and the fixes for invalid JSON.

## 3. Weaknesses in the Gemini part

- **The foundation is unstable.** Gemini-API is a library reverse-engineered from the web. If Google changes the protocol it breaks, and pinning the version does not help because the change is on the server side.
- **Cookies are short-lived.** The library's README warns that cookies taken from Chromium browsers may last only a few hours and cannot be renewed. The README recommends using Firefox.
- **Manual paste is hard to use in practice.** By the example above, 10 iterations means 20 pastes with many images. This approach can rescue one stuck step; it cannot replace the whole loop.
- **Manual paste is not an independent fallback.** If the account is blocked, the web cannot be used either.
- **The official API is ranked too low.** This API supports returning JSON according to a schema, exactly what the loop needs. It should be measured right in Phase 0 instead of being left as an option.
- **Results are not exactly repeatable.** The model on the web side can change, so the criterion "rerunning the sample scene set gives results that meet the checklist" ([line 228](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md?plain=1#L228)) can fail even when the code has not changed. Gemini responses should be saved so the code part can be tested separately.

## 4. Weaknesses in the organic and hybrid branches

- **The machine is not suited to running locally.** The RTX 4050 Laptop has 6GB VRAM. The Hunyuan3D-2 README states 6GB for shape and 16GB for shape with texture. TRELLIS needs at least 16GB and has only been tested on Linux.
- **Dependence on external services.** The realistic path is Tripo or manual GLB upload, which brings third-party costs, quotas and terms. The price in the plan has not been rechecked.
- **Post-processing is underestimated.** Meshes from image-to-3D are usually dense with messy topology. Reducing polys can break UVs and textures, and redoing the UVs requires rebaking the textures. The plan does not mention baking yet.
- **Hybrid objects are the hardest problem but get only one line.** A hand holding an object needs matching position, orientation and contact points, not just a "shared scale convention". They should be dropped from v1.

## 5. Operational and security weaknesses

- **There is no state for waiting on manual paste.** Criterion 4 requires that no state be lost when Gemini fails, but the list at [line 130](https://github.com/anpham79dev/geminiweb2-bridge/blob/8ff2fa581f505b42cf8901235947910e89307211/docs/plan.md?plain=1#L130) has no `waiting_manual_input`.
- **The persistent Blender has no plan for crashes or hangs.** It needs a timeout, automatic restart and rebuilding from JSON. `bpy` commands must run on the main thread, so the RPC needs a queue.
- **The phrase "one process" is misleading.** Blender must be a separate process: the new `bpy` version requires exactly Python 3.13, while the machine has 3.14.
- **The cookie grants access to the Google account, not just Gemini.** Leaking this file is more serious than leaking an API key.
- **The way cookies are kept does not match reality.** "Permission 600" is Linux style; on Windows `icacls` is needed. The library also saves cookies to the temp directory by itself if `GEMINI_COOKIE_PATH` is not set.
- **Storage grows over time.** Each iteration saves many renders and each version saves a GLB, but the plan has no cleanup rule yet.

## 6. Weaknesses in scope and measurement

- **Too broad for a first version:** the loop, the approval interface, the organic branch, hybrid objects, the bpy sandbox and three ways of calling Gemini.
- **Phase 0 lacks three measurements:** generating concept images through Gemini-API, the durability of the persistent Blender, and a comparison with cheaper approaches.
- **The pass thresholds are still blank.** If numbers are not set before measuring, it is very easy to convince yourself that the result has passed.
- **The "sample scene set" has no list yet,** even though it is the condition for gate 2 and criterion 5.
- **There is no condition for stopping the project.** The plan only says that if a gate is not passed, go back and fix.

## 7. The deciding test

Choose 5 objects you really need, at least 3 of them hard-surface objects. Make each one in three ways:

1. Tripo on the web, then adjust by hand in Blender.
2. An AI agent controlling Blender through an existing MCP.
3. Manually paste a prompt into Gemini, get scene JSON, build it with a Blender script and iterate a few times.

Score each result on: resemblance to the request, correct dimensions, ease of editing one part, and the effort you have to put in.

| Result | Decision |
| --- | --- |
| Approach 3 clearly wins on hard-surface objects | Build the app, focusing on hard-surface objects |
| Approach 3 is on par with approach 2 | Use MCP, write only the checking and version storage parts |
| Approach 1 wins almost everything | Drop the loop, build only a GLB post-processing tool |
| Later iterations are no better than the first | Drop the automatic loop and let you give feedback directly |

## 8. Points that still stand

- Allowing only operations from the allowlist to run instead of arbitrary code.
- Checking with code first, AI judging afterwards.
- Immutable versions and approval per version.
- Separating the hard-surface and organic paths.
- Measuring before building in Phase 0.

## 9. If you still go ahead: v1 should be slimmer

- **Keep:** hard-surface objects, scene JSON as the original, the extended operation set, checking with code, version storage, a simple view and approve page.
- **Later:** the organic branch, starting with manual GLB upload.
- **Drop from v1:** hybrid objects, raw bpy, local image-to-3D.

## Basis for these judgments

- **Verified:** the machine's configuration, the Python requirements of `bpy` and `gemini-webapi`, the cookie warning and VRAM requirements in the repos' READMEs.
- **Judgment, not yet measured:** output quality, Gemini's reliability when scoring images, the stability of Gemini-API, and the comparison between the three approaches. Section 7 is for verifying this part.
