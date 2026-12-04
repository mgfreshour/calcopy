# calcopy

Copy events between macOS calendars using EventKit.

Useful when you want a personal calendar to mirror selected events from another calendar without sharing the source calendar itself.

## Requirements

- macOS
- Python 3.7+
- [PDM](https://pdm-project.org/) (recommended)

## Setup

```bash
pdm install
```

The first time you run calcopy, macOS will ask for Calendar access. If it doesn’t, open **System Settings → Privacy & Security → Calendars** and allow Terminal (or your Python interpreter).

## Usage

List available calendars:

```bash
pdm run python main.py list
```

Copy the next week of events from one calendar to another:

```bash
pdm run python main.py copy "Source Calendar" "Target Calendar"
```

Copied events are titled `Copy: …`. Running copy again removes previously copied events from the target calendar first, then copies afresh.

Events you have declined are skipped. Events without attendees are always copied.

## License

MIT
