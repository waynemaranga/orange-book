package main

import (
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"

	// "strconv"
	"strings"

	"github.com/PuerkitoBio/goquery"
)

const (
	baseURL = "https://orangebook.arcelormittal.com/node/%d"
)

var nodeBounds = [2]int{1, 500} // ...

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

// fetchAllExcelLinks fetches all Excel links from the specified node range
func fetchAllExcelLinks() ([]string, error) {
	var excelLinks []string

	for nodeID := nodeBounds[0]; nodeID <= nodeBounds[1]; nodeID++ {
		// Uncomment the following line and comment the previous one for testing with first 5 nodes
		// for nodeID := nodeBounds[0]; nodeID <= 5; nodeID++ {
		fmt.Printf("Fetching node %d...\n", nodeID)

		html, err := fetchPage(nodeID)
		if err != nil {
			fmt.Printf("Error fetching page %d: %v\n", nodeID, err)
			continue
		}

		link, err := parsePage(html)
		if err != nil {
			fmt.Printf("Error parsing page %d: %v\n", nodeID, err)
			continue
		}

		if link != "" {
			fmt.Printf("Found Excel link: %s\n", link)
			excelLinks = append(excelLinks, link)
		}
	}

	return excelLinks, nil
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
	excelLinks, err := fetchAllExcelLinks()
	if err != nil {
		fmt.Printf("Error fetching Excel links: %v\n", err)
		return
	}

	fmt.Printf("Total Excel links found: %d\n", len(excelLinks))

	for _, link := range excelLinks {
		_, err := downloadExcelFile(link, "downloads")
		if err != nil {
			fmt.Printf("Error downloading %s: %v\n", link, err)
		}
	}
}
