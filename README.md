# leaderboard

An always-on-top Windows overlay for BitCraft Online. Choose a skill to see the global top 30 by XP, including levels. Scroll for the full list. Drag the title bar to move the window or resize from an edge. Use windowed or borderless mode if the game covers it.

## Run

Download [Leaderboard.exe](https://github.com/milkdudz-21/leaderboard/releases/latest/download/Leaderboard.exe) and open it on Windows x64. The standalone build is unsigned. Internet access is required. Rankings and submitted names use the [Bitjita API](https://bitjita.com/docs/api). Updates depend on Bitjita's data and occur on launch, skill change, search or refresh.

## Find a player

Press Ctrl+F, type a full in-game name and press Enter or click Find rank. Matching ignores capitalization. The rank stays above the table across skill changes. The overlay checks the first 100 search results for an exact match. Press Esc or click × to clear. Press F5 to refresh.

## Development

Use Windows with Python 3.13 x64 including Tk. Run `python leaderboard.py` from the project folder. To build, run the following in PowerShell.

~~~powershell
python -m pip install pyinstaller==6.22.3
.\build.ps1
~~~

The executable is written to dist/Leaderboard.exe.

## Screenshots

| Global top 30 | Rank outside the top 30 | Highlighted player after switching skills |
| --- | --- | --- |
| ![Forestry ranking](screenshots/top.png) | ![Forestry search](screenshots/search.png) | ![Hunting search](screenshots/highlight.png) |
