package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"

	"github.com/PuerkitoBio/goquery"
)

const (
	baseURL      = "https://orangebook.arcelormittal.com/node/%d"
	linksFile    = "LINKS.txt"
	progressFile = "PROGRESS.json"
)

var nodeBounds = [2]int{1, 500} // Page nodes, 1 to 500 inclusive

// Progress represents scraping progress
type Progress struct {
	LastNode   int      `json:"last_node"`
	FoundLinks []string `json:"found_links"`
}

// loadProgress loads scraping progress from file
func loadProgress() (*Progress, error) {
	progress := &Progress{LastNode: nodeBounds[0] - 1, FoundLinks: []string{}}

	if _, err := os.Stat(progressFile); os.IsNotExist(err) {
		return progress, nil
	}

	data, err := os.ReadFile(progressFile)
	if err != nil {
		return progress, err
	}

	err = json.Unmarshal(data, progress)
	return progress, err
}

// saveProgress saves scraping progress to file
func saveProgress(lastNode int, foundLinks []string) error {
	progress := &Progress{LastNode: lastNode, FoundLinks: foundLinks}

	data, err := json.MarshalIndent(progress, "", "  ")
	if err != nil {
		return err
	}

	return os.WriteFile(progressFile, data, 0644)
}

// saveLinkToFile saves a single link to the links file
func saveLinkToFile(link string) error {
	file, err := os.OpenFile(linksFile, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		return err
	}
	defer file.Close()

	_, err = file.WriteString(link + "\n")
	return err
}

// loadExistingLinks loads existing links from file to avoid duplicates
func loadExistingLinks() (map[string]bool, error) {
	links := make(map[string]bool)

	file, err := os.Open(linksFile)
	if os.IsNotExist(err) {
		return links, nil
	}
	if err != nil {
		return links, err
	}
	defer file.Close()

	scanner := bufio.NewScanner(file)
	for scanner.Scan() {
		links[strings.TrimSpace(scanner.Text())] = true
	}

	return links, scanner.Err()
}

// printProgress prints a simple progress indicator
func printProgress(current, total int, message string) {
	percent := float64(current) / float64(total) * 100
	fmt.Printf("\r[%d/%d] %.1f%% - %s", current, total, percent, message)
	if current == total {
		fmt.Println()
	}
}

// fetchPage fetches the HTML content of a page by node ID
func fetchPage(nodeID int) (string, error) {
	url := fmt.Sprintf(baseURL, nodeID)
	resp, err := http.Get(url)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return "", fmt.Errorf("HTTP error: %d", resp.StatusCode)
	}

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", err
	}

	return string(body), nil
}

// parsePage parses HTML content to find Excel file links
func parsePage(html string) (string, error) {
	doc, err := goquery.NewDocumentFromReader(strings.NewReader(html))
	if err != nil {
		return "", err
	}

	// Find a with class "action-btn-item"
	var href string
	doc.Find("a.action-btn-item").Each(func(i int, s *goquery.Selection) {
		if h, exists := s.Attr("href"); exists && strings.HasSuffix(h, ".xlsx") {
			href = h
		}
	})

	return href, nil
}

// fetchAllExcelLinks fetches all Excel links with progress tracking and persistence
func fetchAllExcelLinks() ([]string, error) {
	// Load previous progress
	progress, err := loadProgress()
	if err != nil {
		return nil, fmt.Errorf("error loading progress: %v", err)
	}

	existingLinks, err := loadExistingLinks()
	if err != nil {
		return nil, fmt.Errorf("error loading existing links: %v", err)
	}

	startNode := progress.LastNode + 1
	fmt.Printf("Resuming from node %d\n", startNode)

	totalNodes := nodeBounds[1] - startNode + 1
	currentNode := 0

	for nodeID := startNode; nodeID <= nodeBounds[1]; nodeID++ {
		currentNode++
		printProgress(currentNode, totalNodes, fmt.Sprintf("Fetching node %d", nodeID))

		html, err := fetchPage(nodeID)
		if err != nil {
			fmt.Printf("\nError fetching page %d: %v\n", nodeID, err)
			continue
		}

		link, err := parsePage(html)
		if err != nil {
			fmt.Printf("\nError parsing page %d: %v\n", nodeID, err)
			continue
		}

		if link != "" && !existingLinks[link] {
			fmt.Printf("\nFound new Excel link: %s\n", link)
			if err := saveLinkToFile(link); err != nil {
				fmt.Printf("Error saving link: %v\n", err)
			} else {
				existingLinks[link] = true
				progress.FoundLinks = append(progress.FoundLinks, link)
			}
		}

		// Save progress every 10 nodes
		if nodeID%10 == 0 {
			if err := saveProgress(nodeID, progress.FoundLinks); err != nil {
				fmt.Printf("\nError saving progress: %v\n", err)
			}
		}

		// Small delay to be respectful to the server
		time.Sleep(100 * time.Millisecond)
	}

	// Save final progress
	if err := saveProgress(nodeBounds[1], progress.FoundLinks); err != nil {
		fmt.Printf("Error saving final progress: %v\n", err)
	}

	// Convert map keys to slice
	var allLinks []string
	for link := range existingLinks {
		allLinks = append(allLinks, link)
	}

	return allLinks, nil
}

// downloadExcelFile downloads an Excel file from the given URL
func downloadExcelFile(url, destFolder string) (string, error) {
	// Create destination folder if it doesn't exist
	if err := os.MkdirAll(destFolder, 0755); err != nil {
		return "", err
	}

	// Extract filename from URL
	filename := filepath.Base(url)
	localFilename := filepath.Join(destFolder, filename)

	// Build full URL if it's a relative path
	fullURL := url
	if strings.HasPrefix(url, "/") {
		fullURL = "https://orangebook.arcelormittal.com" + url
	}

	// Download the file
	resp, err := http.Get(fullURL)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return "", fmt.Errorf("HTTP error: %d", resp.StatusCode)
	}

	// Create the local file
	out, err := os.Create(localFilename)
	if err != nil {
		return "", err
	}
	defer out.Close()

	// Copy the response body to the file
	_, err = io.Copy(out, resp.Body)
	if err != nil {
		return "", err
	}

	fmt.Printf("Downloaded %s\n", localFilename)
	return localFilename, nil
}

func main() {
	fmt.Println("Starting Excel link scraping...")

	excelLinks, err := fetchAllExcelLinks()
	if err != nil {
		fmt.Printf("Error fetching Excel links: %v\n", err)
		return
	}

	fmt.Printf("\nScraping complete! Total Excel links found: %d\n", len(excelLinks))

	if len(excelLinks) > 0 {
		fmt.Printf("Links saved to: %s\n", linksFile)

		// Ask if user wants to download files
		fmt.Print("\nDownload all Excel files? (y/N): ")
		var response string
		fmt.Scanln(&response)

		if strings.ToLower(strings.TrimSpace(response)) == "y" || strings.ToLower(strings.TrimSpace(response)) == "yes" {
			fmt.Println("Downloading Excel files...")

			for i, link := range excelLinks {
				printProgress(i+1, len(excelLinks), fmt.Sprintf("Downloading %s", filepath.Base(link)))

				_, err := downloadExcelFile(link, "downloads")
				if err != nil {
					fmt.Printf("\nError downloading %s: %v\n", link, err)
				}
			}
			fmt.Println("Download complete!")
		}
	} else {
		fmt.Println("No Excel links found.")
	}
}
