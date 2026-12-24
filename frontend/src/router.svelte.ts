export type Route = { page: 'agent' | 'models' } | { page: 'session' | 'project'; id: number }

/** Unknown addresses fall back to the home page. */
function parse(hash: string): Route {
  const path = hash.replace(/^#/, '')
  if (path === '/blender') return { page: 'models' }
  const match = /^\/(sessions|projects)\/(\d+)$/.exec(path)
  if (!match) return { page: 'agent' }
  return { page: match[1] === 'sessions' ? 'session' : 'project', id: Number(match[2]) }
}

class Router {
  route = $state.raw(parse(location.hash))

  constructor() {
    addEventListener('hashchange', () => (this.route = parse(location.hash)))
  }

  go(path: string) {
    location.hash = path
  }
}

export const router = new Router()
