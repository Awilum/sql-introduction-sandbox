# Keyboard shortcuts

## Global

| Keys | Action |
|---|---|
| `Ctrl+Enter` | Run the query in the SQL Console |
| `F5` | Run the query in the SQL Console |
| `Ctrl+L` | Clear the SQL editor |
| `Ctrl+R` | Refresh the current view |
| `Ctrl+Shift+R` | Reset the workspace database |
| `F1` | Open help |
| `?` | Open help (when the editor is not focused) |
| `Tab` / `Shift+Tab` | Move focus between controls |
| `Ctrl+P` | Textual command palette |
| `Ctrl+Q` | Quit |

## Browse

| Keys | Action |
|---|---|
| `↑` / `↓` | Move through rows and update the profile panel |
| `Enter` | Select a row |
| Typing in the filter | Search nickname, email, city, country, rank or guild |

## SQL Console

| Keys | Action |
|---|---|
| `Ctrl+Enter` / `F5` | Run |
| `Ctrl+L` | Clear the editor |
| Standard editing keys | `Ctrl+A`, `Ctrl+C`, `Ctrl+V`, arrows, `Home`, `End`, `Shift` selections |

Typing `?`, `q` or `l` in the editor inserts those characters. Shortcuts fire
only with their modifiers or function keys, so normal typing is never
interrupted.

## Examples

| Keys | Action |
|---|---|
| `↑` / `↓` | Move through topics, then through the examples of the selected topic |
| `Enter` | Select the highlighted topic or example |
| `Tab` | Reach the example action buttons |
| `Ctrl+E` | Jump to the Examples browser from anywhere |

The selected example can be run with `Ctrl+Enter`, loaded into the SQL Console
with **Load into SQL Console**, or copied with **Copy SQL**. **Load all topic
examples** fills the console editor with the whole topic script; nothing runs
automatically. See [usage.md](usage.md#examples).

## Dialogs

| Keys | Action |
|---|---|
| `Escape` | Close the help screen or cancel a confirmation |
| `Tab` | Move between buttons |
| `Enter` | Activate the focused button |

## Terminal notes

- On macOS, some terminals map `Option` rather than `Alt`; use the listed
  `Ctrl` combinations.
- In tmux or screen, `Ctrl+Q` may be captured by the multiplexer. Use the
  command palette (`Ctrl+P`) and search for *Quit*, or configure a prefix that
  leaves `Ctrl+Q` free.
- Resizing below roughly 60×20 makes the layout cramped; the app keeps
  working, but the result table shows fewer rows.
