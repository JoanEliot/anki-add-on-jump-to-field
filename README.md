# Jump to Field Add‑on for Anki 
(github repository: JoanEliot/anki-add-on-jump-to-field)

This add‑on for Anki ca. 2026 lets you quickly and directly navigate to any field in the note editor, whether you are adding a new note or editing an existing one in the Browser. It's extremely helpful if your note types have (too) many fields, but it isn't useful with note types that have fewer than maybe 10 fields.

Jump to Field works by displaying a pop-up when you're in Browse or the Add window for notes. In the pop-up you can select from an alphabetical list of all fields or type to filter the list to matching characters, and then jump directly to that field, with the cursor there so you're ready to edit.   

## Features

- **Keyboard shortcut**: Press `Ctrl+Shift+[` while editing or adding note to open the jump dialog.
- **Toolbar button**: A new button labelled "Jump" is added to the editor’s toolbar in both the Add window and the Browse note editor.
- **Browse menu item**: An entry under the **Edit** menu (`Jump to Field`), just for completeness.
- **Live filtering**: Type to filter fields by their first characters.
- **Natural sorting**: Fields are sorted alphabetically, with numbers ordered naturally (e.g., Field2 comes before Field10).
- **Keyboard friendly**: Use arrow keys to navigate between the search box and the list; press Enter to jump, Esc to cancel.

## Installation

1. Download the `jump_to_field` folder.
2. Place it in your Anki add‑ons folder:
   - **Windows**: `%APPDATA%\Anki2\addons21\` (path to `addons21` will be different in portable installations)
   - **macOS**: `~/Library/Application Support/Anki2/addons21/`
   - **Linux**: `~/.local/share/Anki2/addons21/`
3. Restart Anki.

## Usage

1. Open the Add Cards window or the Browser with an editor visible.
2. Use any of the following:
   - Press `Ctrl+Shift+[`
   - Click the Jump button on the toolbar
   - In the Browser, go to **Edit → Jump to Field**
3. A dialog appears listing all fields. Start typing to filter the list.
4. Select a field with the mouse or arrow keys and press Enter (or double‑click).
5. The editor will scroll to that field and place the cursor inside it.

## Compatibility

Designed for Anki 2.1.50 and later, which includes the modern editor and the `add_cards_did_init` hook.
