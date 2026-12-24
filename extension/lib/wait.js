export const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

/** The first truthy result of check, or its last result when time runs out. */
export async function waitFor(check, timeoutMs, intervalMs = 300) {
  const end = Date.now() + timeoutMs
  for (;;) {
    const result = await check()
    if (result || Date.now() >= end) return result
    await sleep(intervalMs)
  }
}
