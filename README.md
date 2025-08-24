# Orange Book Scraper
## Explanatory Notes <https://orangebook.arcelormittal.com/explanatory-notes>
This tool scrapes Excel file links from the ArcelorMittal Orange Book website. It comes in both Python and Go versions, with built-in progress tracking and the ability to resume if interrupted.

The scraper works by iterating through different page nodes, extracting Excel file links, and saving them to a text file. You can also download all the found files automatically. It handles network errors gracefully and won't re-download files you already have.

## Installation

For **Python**: Install the required packages with `pip install httpx beautifulsoup4 tqdm`, then run `python main.py`.

For **Go**: Run `go mod tidy` to install dependencies, then `go run main.go`.

Both versions do the same thing - they scan through website nodes (6-300 by default), find Excel file links, and save them to `LINKS.txt`. The scraper also saves its progress, so if something goes wrong, you can just run it again and it'll pick up where it left off.

## Configuration

You can change which nodes to scan by modifying the bounds in the code. In Python, look for `NODE_BOUNDS = [6, 300]` in `main.py`. In Go, find `var nodeBounds = [2]int{6, 85}` in `main.go`.

The scraper creates a few files: `LINKS.txt` contains all the found URLs, `scraping_progress.json` tracks where you left off, and any downloads go into a `downloads/` folder.

## Details

The Python version uses `httpx` for HTTP requests, `beautifulsoup4` for parsing HTML, and `tqdm` for nice progress bars. It's a bit heavier but gives you more visual feedback and handles interruptions well.

The Go version is lighter and faster to start up. It uses `goquery` for HTML parsing and the standard `net/http` library. It creates a single executable file that you can run anywhere without installing dependencies.

Both handle network errors, malformed pages, and interruptions gracefully. If something goes wrong, just run the scraper again and it'll continue from where it stopped.

## Troubleshooting

If you get network errors, the scraper will try to continue with other pages. Make sure you have write permissions in the directory where you're running it.

To start over from scratch, delete `LINKS.txt`, `scraping_progress.json`, and the `downloads/` folder.

## License

See [LICENSE.md](./LICENSE.md) for details.