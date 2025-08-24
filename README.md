# Orange Book Scraper

A robust web scraper for extracting Excel file links from the ArcelorMittal Orange Book website. Available in both Python and Go implementations with progress tracking, persistence, and error handling.

## Features

- 🚀 **Dual Implementation**: Both Python and Go versions available
- 📊 **Progress Tracking**: Visual progress bars and status updates
- 💾 **Persistence**: Resume interrupted scraping sessions
- 🔄 **Duplicate Prevention**: Avoid re-downloading existing links
- 📁 **Organized Output**: Links saved to text file, downloads to dedicated folder
- ⚡ **Error Handling**: Graceful handling of network errors and parsing failures
- 🎯 **Configurable Range**: Easy to modify node ranges for targeted scraping

## Quick Start

### Python Version

1. **Install dependencies**:
   ```bash
   pip install httpx beautifulsoup4 tqdm
   ```

2. **Run the scraper**:
   ```bash
   python main.py
   ```

### Go Version

1. **Install dependencies**:
   ```bash
   go mod tidy
   ```

2. **Run the scraper**:
   ```bash
   go run main.go
   ```

## How It Works

Both implementations follow the same logic:

1. **Node Range Scanning**: Iterates through node IDs (6-85 by default)
2. **HTML Parsing**: Extracts Excel file links from each page
3. **Link Storage**: Saves unique links to `excel_links.txt`
4. **Progress Persistence**: Saves progress to `scraping_progress.json`
5. **Optional Download**: Prompts to download all found Excel files

## Configuration

### Node Range
Modify the node bounds in either implementation:

**Python (`main.py`)**:
```python
NODE_BOUNDS = [6, 85]  # Start and end node IDs
```

**Go (`main.go`)**:
```go
var nodeBounds = [2]int{6, 85}  // Start and end node IDs
```

### Output Files
- `excel_links.txt` - List of found Excel file URLs (one per line)
- `scraping_progress.json` - Progress tracking data
- `downloads/` - Directory for downloaded Excel files

## Python Implementation Details

**Key Libraries**:
- `httpx`: Modern HTTP client with async support
- `beautifulsoup4`: HTML parsing and CSS selector support
- `tqdm`: Progress bars for better UX

**Features**:
- Colored progress bars with rate/time estimates
- Keyboard interrupt handling (Ctrl+C)
- Automatic retry logic for failed requests
- Memory-efficient streaming downloads

## Go Implementation Details

**Key Libraries**:
- `goquery`: jQuery-like DOM manipulation
- `net/http`: Standard HTTP client
- `encoding/json`: Progress persistence

**Features**:
- Lightweight progress indicators
- Concurrent-safe file operations
- Built-in rate limiting (100ms delay)
- Zero external dependencies for core functionality

## Performance Comparison

| Feature             | Python               | Go                      |
| ------------------- | -------------------- | ----------------------- |
| Memory Usage        | Higher (due to libs) | Lower (compiled binary) |
| Startup Time        | ~1-2 seconds         | ~100ms                  |
| HTTP Performance    | Excellent (httpx)    | Good (net/http)         |
| Progress Display    | Rich (tqdm)          | Simple text             |
| Binary Distribution | No                   | Yes (single executable) |

## Error Handling

Both implementations handle:
- Network timeouts and connection errors
- HTTP 4xx/5xx status codes
- Malformed HTML content
- File system permissions
- Interrupted execution (saves progress)

## File Structure

```
orange-book/
├── main.py                 # Python implementation
├── main.go                 # Go implementation
├── go.mod                  # Go module definition
├── pyproject.toml          # Python project configuration
├── excel_links.txt         # Output: found links (created at runtime)
├── scraping_progress.json  # Progress tracking (created at runtime)
├── downloads/              # Downloaded Excel files (created at runtime)
└── README.md              # This file
```

## Troubleshooting

### Common Issues

1. **Network Errors**: The scraper includes retry logic and continues on individual page failures
2. **Permission Denied**: Ensure write permissions for the working directory
3. **Memory Usage**: For large ranges, consider processing in smaller batches

### Resume Functionality

If scraping is interrupted:
- Python: Run `python main.py` again - it will resume from the last saved progress
- Go: Run `go run main.go` again - it will resume from the last saved progress

### Reset Progress

To start fresh, delete these files:
```bash
rm excel_links.txt scraping_progress.json
rm -rf downloads/
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test both Python and Go implementations
5. Submit a pull request

## License

This project is provided as-is for educational and research purposes. Please respect the target website's robots.txt and terms of service.

## Changelog

### v1.0.0
- Initial release with Python and Go implementations
- Progress tracking and persistence
- Error handling and resume functionality
- Interactive download prompts
