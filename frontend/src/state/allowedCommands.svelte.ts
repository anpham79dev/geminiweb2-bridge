import { autoApi } from '../api/auto'

/** The commands Auto mode may run in one project folder, edited as lines of text. */
export class AllowedCommands {
  text = $state('')
  /** The folder the text belongs to, empty while nothing is loaded. */
  workspace = $state('')

  load = async (workspace: string) => {
    this.workspace = this.text = ''
    if (!workspace) return
    this.text = (await autoApi.commands(workspace)).commands.join('\n')
    this.workspace = workspace
  }

  save = async () => {
    this.text = (await autoApi.saveCommands(this.workspace, this.text.split('\n'))).commands.join('\n')
  }
}
