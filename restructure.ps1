$base = "c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# ============================================================
# PHASE 1: Rename old sections (reverse order to avoid collisions)
# ============================================================

Write-Host "Phase 1: Renaming sections..."

# 09_Guides -> 10_Guides
Rename-Item "$base\09_Guides" "10_Guides"
Get-ChildItem "$base\10_Guides" -Filter "*.md" | ForEach-Object {
    $oldNum = [int]($_.Name.Substring(0, 3))
    $newNum = $oldNum + 10
    $newName = "{0:D3}{1}" -f $newNum, $_.Name.Substring(3)
    Rename-Item $_.FullName $newName
}
Write-Host "  09_Guides -> 10_Guides done"

# 08_Safety -> 09_Safety
Rename-Item "$base\08_Safety" "09_Safety"
Get-ChildItem "$base\09_Safety" -Filter "*.md" | ForEach-Object {
    $oldNum = [int]($_.Name.Substring(0, 3))
    $newNum = $oldNum + 10
    $newName = "{0:D3}{1}" -f $newNum, $_.Name.Substring(3)
    Rename-Item $_.FullName $newName
}
Write-Host "  08_Safety -> 09_Safety done"

# 07_Listings_Quality -> 08_Listings_Quality
Rename-Item "$base\07_Listings_Quality" "08_Listings_Quality"
Get-ChildItem "$base\08_Listings_Quality" -Filter "*.md" | ForEach-Object {
    $oldNum = [int]($_.Name.Substring(0, 3))
    $newNum = $oldNum + 10
    $newName = "{0:D3}{1}" -f $newNum, $_.Name.Substring(3)
    Rename-Item $_.FullName $newName
}
Write-Host "  07_Listings_Quality -> 08_Listings_Quality done"

# ============================================================
# PHASE 2: Create 07_Business and move dealer files
# ============================================================

Write-Host "Phase 2: Creating 07_Business..."

New-Item -ItemType Directory -Path "$base\07_Business" -Force | Out-Null

$moves = @(
    @("049-Dealer-Best-Practices.md", "065-Dealer-Best-Practices.md"),
    @("050-Uploading-Inventory.md", "066-Uploading-Inventory.md"),
    @("051-Managing-Listings.md", "067-Managing-Listings.md"),
    @("052-Handling-Leads.md", "068-Handling-Leads.md"),
    @("053-Dealer-Reputation.md", "069-Dealer-Reputation.md"),
    @("054-Dealer-FAQ.md", "070-Dealer-Packages.md")
)

foreach ($m in $moves) {
    Move-Item "$base\05_Showrooms\$($m[0])" "$base\07_Business\$($m[1])"
    Write-Host "  Moved $($m[0]) -> $($m[1])"
}

# ============================================================
# PHASE 3: Swap 045 and 046 in 05_Showrooms
# ============================================================

Write-Host "Phase 3: Swapping 045/046..."

Rename-Item "$base\05_Showrooms\045-Finding-Dealers.md" "TEMP-045.md"
Rename-Item "$base\05_Showrooms\046-Showroom-Profiles.md" "045-Showroom-Profiles.md"
Rename-Item "$base\05_Showrooms\TEMP-045.md" "046-Finding-Dealers.md"

Write-Host "  045-Showroom-Profiles, 046-Finding-Dealers"

# ============================================================
# PHASE 4: Create placeholder files (handled separately)
# ============================================================

Write-Host "Phase 4: Placeholders will be created separately"

# ============================================================
# PHASE 5: Fix ALL internal links
# ============================================================

Write-Host "Phase 5: Fixing links..."

$fileRenames = @{
    "049-Dealer-Best-Practices" = "065-Dealer-Best-Practices"
    "050-Uploading-Inventory"   = "066-Uploading-Inventory"
    "051-Managing-Listings"     = "067-Managing-Listings"
    "052-Handling-Leads"        = "068-Handling-Leads"
    "053-Dealer-Reputation"     = "069-Dealer-Reputation"
    "054-Dealer-FAQ"            = "070-Dealer-Packages"
    "045-Finding-Dealers"       = "046-Finding-Dealers"
    "046-Showroom-Profiles"     = "045-Showroom-Profiles"
}

# Add Listings Quality renumbering (065->075 through 074->084)
65..74 | ForEach-Object {
    $old3 = "{0:D3}" -f $_
    $new3 = "{0:D3}" -f ($_ + 10)
    $files = Get-ChildItem "$base\08_Listings_Quality" -Filter "$new3-*.md"
    if ($files) {
        $bn = $files[0].BaseName
        $oldBn = $old3 + $bn.Substring(3)
        $fileRenames[$oldBn] = $bn
    }
}

# Add Safety renumbering (075->085 through 084->094)
75..84 | ForEach-Object {
    $old3 = "{0:D3}" -f $_
    $new3 = "{0:D3}" -f ($_ + 10)
    $files = Get-ChildItem "$base\09_Safety" -Filter "$new3-*.md"
    if ($files) {
        $bn = $files[0].BaseName
        $oldBn = $old3 + $bn.Substring(3)
        $fileRenames[$oldBn] = $bn
    }
}

# Add Guides renumbering (085->095 through 100->110)
85..100 | ForEach-Object {
    $old3 = "{0:D3}" -f $_
    $new3 = "{0:D3}" -f ($_ + 10)
    $files = Get-ChildItem "$base\10_Guides" -Filter "$new3-*.md"
    if ($files) {
        $bn = $files[0].BaseName
        $oldBn = $old3 + $bn.Substring(3)
        $fileRenames[$oldBn] = $bn
    }
}

Write-Host "  Total renames: $($fileRenames.Count)"
$fileRenames.GetEnumerator() | Sort-Object Name | ForEach-Object {
    Write-Host "    $($_.Name) -> $($_.Value)"
}

# Apply to all .md files
$allMdFiles = Get-ChildItem $base -Recurse -Filter "*.md" | Where-Object { $_.FullName -notlike "*\.git*" }

foreach ($file in $allMdFiles) {
    $content = [System.IO.File]::ReadAllText($file.FullName, [System.Text.Encoding]::UTF8)
    $changed = $false
    foreach ($entry in $fileRenames.GetEnumerator()) {
        $old = $entry.Name
        $new = $entry.Value
        if ($content.Contains($old)) {
            $content = $content.Replace($old, $new)
            $changed = $true
        }
    }
    if ($changed) {
        [System.IO.File]::WriteAllText($file.FullName, $content, [System.Text.Encoding]::UTF8)
        Write-Host "  Updated: $($file.Name)"
    }
}

Write-Host ""
Write-Host "=== RESTRUCTURING COMPLETE ==="
