package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

type ArtPayload struct {
	ID        string   `json:"id,omitempty"`
	DateKey   string   `json:"dateKey,omitempty"`
	Title     string   `json:"title"`
	Category  string   `json:"category,omitempty"`
	IsNew     bool     `json:"isNew,omitempty"`
	IsDaily   bool     `json:"isDaily,omitempty"`
	Cols      int      `json:"cols"`
	Rows      int      `json:"rows"`
	Size      int      `json:"size,omitempty"`
	Palette   []string `json:"palette"`
	RLE       string   `json:"rle"`
}

func encodeRLE(grid [][]int) string {
	var out strings.Builder
	for rIdx, row := range grid {
		if rIdx > 0 {
			out.WriteByte(';')
		}
		if len(row) == 0 {
			continue
		}
		cur := row[0]
		cnt := 1
		firstToken := true
		writeToken := func(val, count int) {
			if !firstToken {
				out.WriteByte(',')
			}
			firstToken = false
			out.WriteString(strconv.Itoa(val))
			if count > 1 {
				out.WriteByte(':')
				out.WriteString(strconv.Itoa(count))
			}
		}
		for i := 1; i < len(row); i++ {
			if row[i] == cur {
				cnt++
			} else {
				writeToken(cur, cnt)
				cur = row[i]
				cnt = 1
			}
		}
		writeToken(cur, cnt)
	}
	return out.String()
}

func downsampleGrid(grid [][]int, maxDim int) (int, int, [][]int) {
	rows := len(grid)
	if rows == 0 {
		return 0, 0, nil
	}
	cols := len(grid[0])
	if cols == 0 {
		return 0, 0, nil
	}
	if cols <= maxDim && rows <= maxDim {
		return cols, rows, grid
	}
	var tCols, tRows int
	if cols >= rows {
		tCols = maxDim
		tRows = (rows*maxDim + cols/2) / cols
		if tRows < 1 {
			tRows = 1
		}
	} else {
		tRows = maxDim
		tCols = (cols*maxDim + rows/2) / rows
		if tCols < 1 {
			tCols = 1
		}
	}
	out := make([][]int, tRows)
	for tr := 0; tr < tRows; tr++ {
		sr := (tr * rows) / tRows
		if sr >= rows {
			sr = rows - 1
		}
		srcRow := grid[sr]
		dstRow := make([]int, tCols)
		for tc := 0; tc < tCols; tc++ {
			sc := (tc * cols) / tCols
			if sc >= len(srcRow) {
				sc = len(srcRow) - 1
			}
			dstRow[tc] = srcRow[sc]
		}
		out[tr] = dstRow
	}
	return tCols, tRows, out
}

func parseGrid(raw any) ([][]int, error) {
	rowsAny, ok := raw.([]any)
	if !ok {
		return nil, fmt.Errorf("grid is not an array")
	}
	grid := make([][]int, len(rowsAny))
	for r, rowAny := range rowsAny {
		colsAny, ok := rowAny.([]any)
		if !ok {
			return nil, fmt.Errorf("grid row %d is not an array", r)
		}
		row := make([]int, len(colsAny))
		for c, valAny := range colsAny {
			f, ok := valAny.(float64)
			if !ok {
				return nil, fmt.Errorf("grid cell (%d,%d) is not a number", r, c)
			}
			row[c] = int(f)
		}
		grid[r] = row
	}
	return grid, nil
}

func toInt(v any) int {
	if f, ok := v.(float64); ok {
		return int(f)
	}
	return 0
}

func toString(v any) string {
	if s, ok := v.(string); ok {
		return s
	}
	return ""
}

func toBool(v any) bool {
	if b, ok := v.(bool); ok {
		return b
	}
	return false
}

func toStringSlice(v any) []string {
	arr, ok := v.([]any)
	if !ok {
		return nil
	}
	out := make([]string, 0, len(arr))
	for _, x := range arr {
		if s, ok := x.(string); ok {
			out = append(out, s)
		}
	}
	return out
}

func sanitizeKey(s string) string {
	var b strings.Builder
	for _, r := range strings.ToLower(s) {
		if (r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') || r == '-' || r == '_' {
			b.WriteRune(r)
		} else if r == ' ' {
			b.WriteByte('_')
		}
	}
	res := strings.Trim(b.String(), "_-")
	if res == "" {
		return "item"
	}
	return res
}

func packJSFile(jsPath, prefix, outDir, webDirPrefix string) (int, int, int64, int64, error) {
	rawBytes, err := os.ReadFile(jsPath)
	if err != nil {
		return 0, 0, 0, 0, err
	}
	idx := bytes.IndexByte(rawBytes, '[')
	if idx < 0 {
		return 0, 0, 0, 0, fmt.Errorf("array not found in %s", jsPath)
	}
	jsonPart := bytes.TrimSpace(rawBytes[idx:])
	jsonPart = bytes.TrimSuffix(jsonPart, []byte(";"))

	var items []map[string]any
	if err := json.Unmarshal(jsonPart, &items); err != nil {
		return 0, 0, 0, 0, fmt.Errorf("unmarshal %s: %w", jsPath, err)
	}

	if err := os.MkdirAll(outDir, 0o755); err != nil {
		return 0, 0, 0, 0, err
	}

	packedCount := 0
	for i, item := range items {
		gridRaw, hasGrid := item["grid"]
		if !hasGrid {
			// Ensure existing packed items stay synced with full-resolution crisp thumbRle from dataFile
			dataFile := toString(item["dataFile"])
			if dataFile != "" {
				if rawArt, err := os.ReadFile(filepath.FromSlash(dataFile)); err == nil {
					var payload ArtPayload
					if err := json.Unmarshal(rawArt, &payload); err == nil && payload.RLE != "" {
						if payload.RLE != toString(item["thumbRle"]) || toInt(item["thumbCols"]) != payload.Cols || toInt(item["thumbRows"]) != payload.Rows {
							item["thumbCols"] = payload.Cols
							item["thumbRows"] = payload.Rows
							item["thumbRle"] = payload.RLE
							item["palette"] = payload.Palette
							packedCount++
						}
					}
				}
			}
			continue
		}
		grid, err := parseGrid(gridRaw)
		if err != nil {
			return 0, 0, 0, 0, fmt.Errorf("item %d in %s: %w", i, jsPath, err)
		}

		cols := toInt(item["cols"])
		rows := toInt(item["rows"])
		if rows == 0 && len(grid) > 0 {
			rows = len(grid)
			cols = len(grid[0])
		}

		key := toString(item["id"])
		if key == "" {
			key = toString(item["dateKey"])
		}
		if key == "" {
			key = fmt.Sprintf("sticker_%02d_%s", i+1, sanitizeKey(toString(item["title"])))
		} else {
			key = sanitizeKey(key)
		}

		fullRLE := encodeRLE(grid)
		payload := ArtPayload{
			ID:       toString(item["id"]),
			DateKey:  toString(item["dateKey"]),
			Title:    toString(item["title"]),
			Category: toString(item["category"]),
			IsNew:    toBool(item["isNew"]),
			IsDaily:  toBool(item["isDaily"]),
			Cols:     cols,
			Rows:     rows,
			Size:     toInt(item["size"]),
			Palette:  toStringSlice(item["palette"]),
			RLE:      fullRLE,
		}

		artBytes, err := json.Marshal(payload)
		if err != nil {
			return 0, 0, 0, 0, err
		}
		outFile := filepath.Join(outDir, key+".json")
		if err := os.WriteFile(outFile, artBytes, 0o644); err != nil {
			return 0, 0, 0, 0, err
		}

		delete(item, "grid")
		item["thumbCols"] = cols
		item["thumbRows"] = rows
		item["thumbRle"] = fullRLE
		item["dataFile"] = webDirPrefix + "/" + key + ".json"
		packedCount++
	}

	indexJSON, err := json.Marshal(items)
	if err != nil {
		return 0, 0, 0, 0, err
	}
	var outBuf bytes.Buffer
	outBuf.WriteString(prefix)
	outBuf.Write(indexJSON)
	outBuf.WriteString(";\n")

	if err := os.WriteFile(jsPath, outBuf.Bytes(), 0o644); err != nil {
		return 0, 0, 0, 0, err
	}

	return len(items), packedCount, int64(len(rawBytes)), int64(outBuf.Len()), nil
}

func main() {
	root := "."
	if _, err := os.Stat(filepath.Join(root, "js", "cards-art.js")); err != nil {
		fmt.Fprintf(os.Stderr, "Run from repository root: %v\n", err)
		os.Exit(1)
	}

	totalC, packedC, beforeC, afterC, err := packJSFile(
		filepath.Join(root, "js", "cards-art.js"),
		"export const CARDS_ARTWORKS = ",
		filepath.Join(root, "data", "arts"),
		"data/arts",
	)
	if err != nil {
		fmt.Fprintf(os.Stderr, "cards-art error: %v\n", err)
		os.Exit(1)
	}

	totalD, packedD, beforeD, afterD, err := packJSFile(
		filepath.Join(root, "js", "daily-stickers.js"),
		"export const DAILY_STICKERS = ",
		filepath.Join(root, "data", "daily"),
		"data/daily",
	)
	if err != nil {
		fmt.Fprintf(os.Stderr, "daily-stickers error: %v\n", err)
		os.Exit(1)
	}

	fmt.Printf("Packed cards-art.js: %d items (%d newly packed), %.1f KB -> %.1f KB\n",
		totalC, packedC, float64(beforeC)/1024.0, float64(afterC)/1024.0)
	fmt.Printf("Packed daily-stickers.js: %d items (%d newly packed), %.1f KB -> %.1f KB\n",
		totalD, packedD, float64(beforeD)/1024.0, float64(afterD)/1024.0)
}
