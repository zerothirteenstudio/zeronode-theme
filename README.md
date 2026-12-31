<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/cover-light.png">
  <img src="images/cover-dark.png" width="960" alt="Zeronode. A theme for Obsidian, built for working in. Dark and light.">
</picture>

# Zeronode

Zeronode is a theme for [Obsidian](https://obsidian.md), made by Zerothirteen Studio for working in a vault all day: reading long notes, following tasks and finding your way round. It comes in dark and light, for a desktop, an iPad and a phone.

![The whole window in dark: the file list, a note with its properties, a callout and a table, and the outline](images/window-dark.png)

![The same window in light: a white page inside a light grey frame](images/window-light.png)

## How it is put together

- **A page and a frame.** The note is the page. The ribbon, the side panels, the tab strip and the status bar are the frame around it. In dark the page is the darkest surface and the frame sits one step lighter. In light the page is white and the frame sits one step darker.
- **Colour means status.** Violet marks links, today and the keyboard focus. Grey, lavender, amber, turquoise and rose mean open, in progress, waiting, done and urgent, and they mean the same in a note, in a task view and on a board. Everything else is neutral.
- **One typeface.** Everything you read or press is set in one face. A mono face appears only where columns have to line up: code blocks, and raw YAML and raw tables in source mode.
- **One scale.** Every size is 16px multiplied or divided by 1.25 (12.8, 16, 20, 25, 31.25, 39.06). Every space is a multiple of 4px.
- **An app, not a web page.** Controls are toolbar items: an icon and a word, with no border and no fill. A filled button appears only as the default answer in a dialog.
- **Measured.** Contrast was measured in the running app, in both modes, and the colours were corrected until every text and mark passed. See [Accessibility](#accessibility).

## What it styles

### Dark and light

- Both modes use the same structure, so switching mode changes the colours and nothing else. It follows Obsidian's "Adapt to system" setting.
- Three planes: the frame, the page and cards. A card (a table, a callout, a code block, a board card) has a border and no shadow. Only pop-ups have a shadow.
- A row under the pointer and a selected row each differ from the surface under them by a fixed step, so a state is visible without colour.
- A tooltip is dark in both modes.

### Reading and writing

- One text column, 40 times the text size wide (640px at 16px, about 80 characters a line). A wide table may grow past it.
- Size says the level: each heading is 1.25 times the one below it. Weight says the role: Regular to read, Medium for headings and bold text, Bold once, for the note's title. Brightness says the voice: structure and stress are brighter than running text.
- The space above a heading follows its level, and no heading or paragraph ends on a single short word.
- Lists have indent guides. A number in a list is content; a bullet stays quiet.
- In editing, a quiet band marks the line the caret is on, and markdown's own punctuation steps back.
- Links are underlined with a soft line that firms up under the pointer. An unresolved link has a dashed line. A tag is a quiet chip, and a highlight is a soft violet fill.
- A quote is indented behind a rule. An embedded note has no box.

| Dark | Light |
|---|---|
| ![A note in dark: a quote, a table, a code block and four callouts](images/note-dark.png) | ![A note in light: the title, properties, running text, headings and lists](images/note-light.png) |

### Properties, tables, callouts and code

- **Properties** are a plain list under the title: the name, then the value. There is no box and no line between rows; one hairline closes the block. A link to another note looks like a link, a plain value is a quiet chip, and the type icon and the remove button show only when a row is in use.
- **Tables** are a card with a quiet header row and numbers set at equal widths.
- **Callouts** come in three colours, and the colour is the meaning: violet for a note, amber for a warning or a question, rose for something important or broken. Every kind the theme does not name is the plain violet one, so a title never sits in one colour on a fill of another.
- **Code blocks** are set in the mono face. Inline code is set in the text face inside a chip.

### Tasks in a note

Each state has its own shape, so it reads without colour.

| You type | It means | It shows |
|---|---|---|
| `- [ ]` | Open | An empty ring |
| `- [/]` | In progress | A ring half filled in lavender |
| `- [?]` | Waiting, or an open question | Three dots in an amber ring |
| `- [!]` | Important | A rose disc, the one warm mark |
| `- [>]` and `- [<]` | Passed on, and scheduled | An arrow in a quiet ring |
| `- [x]` | Done | A turquoise disc with a tick; the line steps back one tone |
| `- [-]` | Cancelled | A dash, and the line is struck through |

### Task views (TaskNotes 5)

The theme styles the task list, the board, the agenda and the calendar of the [TaskNotes](https://github.com/callumalpass/tasknotes) plugin.

- **Status, by stage.** Not started is grey, under way lavender, finished turquoise, whatever you call your statuses. A status named `waiting`, `blocked` or `review` is amber. Task marks, group headings, board columns, the status menu and the calendar's task marks all take the same colours, in place of the ones picked in TaskNotes. A status with an icon of its own keeps its TaskNotes colour, unless it is called `open`, `in-progress`, `review` or `done`.
- **Priority.** Only High carries a mark at rest: a rose bar and dot. The theme knows it by the priority value `high`. The other levels keep their slot, so titles stay aligned, and show a grey dot under the pointer or on keyboard focus.
- **Dates, in three steps.** A coming date is plain. A planned day that has passed is amber. A due date that is today or past is rose. A finished task keeps no warning colour.
- **Finished tasks** step back by colour and stay readable. Only a skipped or cancelled task is struck through.
- **The list.** A hairline above each row and room inside it, so a long list scans as rows. The view's "properties on a new line" option gives two-line rows, with the date and tags spaced alike under the title.
- **The board.** Columns are wells that hold real cards.
- **The agenda.** In the week strip, today is a ring and the selected day a quiet fill, so the two can be told apart. The date rail shows a large day number over the weekday. Days with nothing on them are dimmed.

![The task list, grouped by status: open, in progress, waiting and done, each with its own mark and colour](images/tasks.png)

![The board in light: four columns of cards, with the urgent ones marked in rose](images/board.png)

![The agenda: a week strip above the days, with each task under its date](images/agenda.png)

### The graph

![The graph in dark: notes coloured by folder, with a legend in the corner that names each colour](images/graph.png)

- The graph is drawn on the dark page in both modes. Obsidian stores one colour for each colour group, so the colours cannot follow the mode, and they were picked against the dark ground.
- A legend in the corner can name your colour groups. It is off until you switch it on and name them. See [The graph's colours and legend](#the-graphs-colours-and-legend).
- The graph's settings panel is a card while it is open and two bare buttons while it is closed.

### The window around the note

- **File list.** Obsidian draws no icons here, so the theme adds them: a folder that shows open or closed, and a file. Folders carry the structure and files are the quieter level. The open note is the only filled row.
- **Tabs and the breadcrumb.** The active tab is set in Medium, the others in Regular. The breadcrumb is small and quiet.
- **Keyboard focus** is one mark everywhere: a 2px ring, 2px clear of the item.
- **Pop-ups.** The command palette, menus, dialogs and notices. The selected row is a tone, and keyboard shortcuts are outlined keys.
- **Search and side panels.** Counts are set at equal widths, and a search match is marked with a soft fill.
- **Bases and canvas.** A Bases card is a bordered card with no shadow, and a canvas card has no shadow.
- **Obsidian Git.** In the source control view the change letters are coloured: modified amber, deleted rose, added turquoise.

### iPad and phone

- File rows, property fields and toolbar buttons are at least 44px high.
- Text in the file list, in tabs and in properties is 16px, and checkboxes are 24px.

### Accessibility

- In the views that were measured on a desktop (the task list, board, agenda and calendar, a note in reading and in editing, a Bases view, the command palette, the graph and Settings), text reaches at least 4.5 to 1 against the surface it sits on, and icons and status marks at least 3 to 1, rows under the pointer and selected rows included. The exceptions are controls that Obsidian itself draws as inactive.
- No state depends on colour alone: task marks have shapes, and hover and selection are fills.
- Every item you can reach with the keyboard shows the same focus ring.
- The theme honours the system's "reduce motion" setting.

## What you need

- Obsidian 1.9.0 or later.
- Zeronode is used on a Mac and an iPad. It has not been tested on Windows, Linux, Android or an iPhone yet, so if something looks wrong there, please open an issue.
- Optional: TaskNotes 5 for the task views, Obsidian Git for the source control colours, and Style Settings for the graph's legend.
- **Fonts.** The theme uses Neue Haas Grotesk (a commercial typeface) when it is installed, and Helvetica Neue on Apple devices. Everywhere else it uses Inter, which is packed inside the theme, so nothing is downloaded and there is nothing to install. The packed copy covers Latin, Greek, Cyrillic and Vietnamese; other alphabets show in the device's own font. Code uses Fira Code when it is installed, and the system's mono face when it is not. A font you choose under Settings → Appearance → Font replaces these.

## Install

Zeronode is not in Obsidian's own list of themes yet, so install it by hand:

1. Download [`manifest.json`](manifest.json) and [`theme.css`](theme.css) from this repository.
2. In your vault, create the folder `.obsidian/themes/Zeronode/` and put both files in it.
3. In Obsidian, open Settings → Appearance and pick Zeronode under Themes.

If the file list looks uneven after you switch from another theme, restart Obsidian once: it measures those rows when it starts.

## The graph's colours and legend

Colour groups are an Obsidian setting, kept in each vault and on each device, so the theme cannot make them for you. In the graph's settings, add a group with a search of your own and give it one of these seven colours. They were picked to stay apart from each other on the dark ground.

| Colour | Value |
|---|---|
| Rose | `#e5788a` |
| Lavender | `#baaddf` |
| Turquoise | `#03dac5` |
| Violet | `#8367c7` |
| Amber | `#e8b583` |
| White | `#f1f2f6` |
| Grey | `#9a9aa4` |

To show what each colour means, install the [Style Settings](https://github.com/community-archive/obsidian-style-settings) plugin, open its settings, and under Zeronode switch on **Graph legend** and type a name beside each colour you use. A colour without a name is left out. In a name, use a curly apostrophe (’): the plugin cannot take a straight one.

Change graph settings with only one graph tab open. Every open graph tab keeps its own copy of the settings and saves the whole copy, so an older tab can overwrite what you just entered.

## Other settings the theme cannot make for you

**Dark and light.** Settings → Appearance → Base color scheme. "Adapt to system" follows your device.

**TaskNotes.** Two options live in the plugin's own view settings: "Property layout: Always new line" gives two-line rows on a desktop (touch devices have them already), and the agenda has an option to list overdue tasks under today.

## Build it from the tokens

`theme.css` is generated. Every colour, size and type setting lives in `tokens.json`; change it there and rebuild. Both scripts need Python 3 and nothing else; the cover also needs Google Chrome. The trimmed Inter is made by `fonts/build_font.py`, which says what it needs; you only run it to change which characters are kept.

```bash
python3 build_theme.py tokens.json . Zeronode
```

```bash
python3 build_cover.py
```

To fit the theme to one vault, give `build_theme.py` an edition file as a fourth argument. It can put a mark beside the vault's name, fix the legend's names in the theme, and leave Inter out. The top of the script lists the keys.

## Licence and credits

Zeronode is released under the [MIT License](LICENSE).

The folder and file icons in the file list are from [Lucide](https://lucide.dev), under the ISC License. The packed typeface is [Inter](https://github.com/rsms/inter), under the SIL Open Font License 1.1. See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
