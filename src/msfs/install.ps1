# Install only the generated package. No writes to Content.xml, other scenery, or user options.
param([ValidateRange(0,86400)][int]$WaitForExitSeconds = 0)
$ErrorActionPreference = 'Stop'
$slug = 'tianfu-airport-zutf-chengdu'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$source = (Resolve-Path -LiteralPath (Join-Path $project "MSFS2024\Packages\$slug")).Path
$cfg = Join-Path $env:APPDATA 'Microsoft Flight Simulator 2024\UserCfg.opt'
$line = Get-Content -LiteralPath $cfg | Where-Object { $_ -match '^InstalledPackagesPath "' } | Select-Object -First 1
if ($line -notmatch '^InstalledPackagesPath "(.+)"') {throw 'MSFS 2024 package path missing.'}
$packages = (Resolve-Path -LiteralPath $Matches[1]).Path
$community = (Resolve-Path -LiteralPath (Join-Path $packages 'Community2024')).Path
$destination = Join-Path $community $slug
$sim = @(Get-Process -Name FlightSimulator2024 -ErrorAction SilentlyContinue)
if ($sim.Count -and $WaitForExitSeconds -gt 0) {
    Write-Output "Waiting for MSFS to exit normally, PID $($sim.Id -join ',')."
    $sim | Wait-Process -Timeout $WaitForExitSeconds -ErrorAction SilentlyContinue
}
function Assert-TianfuSimulatorClosed {
    if (Get-Process -Name FlightSimulator2024 -ErrorAction SilentlyContinue) {throw 'MSFS is running. Package left unchanged.'}
}
Assert-TianfuSimulatorClosed
$manifest = Get-Content -Raw -LiteralPath (Join-Path $source 'manifest.json') | ConvertFrom-Json
if ($manifest.content_type -ne 'SCENERY' -or $manifest.creator -ne 'Tianfu Scenery') { throw 'Unexpected package.' }
$entries = (Get-Content -Raw -LiteralPath (Join-Path $source 'layout.json') | ConvertFrom-Json).content
if ($entries.Count -lt 18) {throw 'Incomplete package.'}
$report = Get-Content -Raw -LiteralPath (Join-Path $project 'docs\msfs_validation.json') | ConvertFrom-Json
if ($report.sdkReportedErrors -ne 0 -or $report.build.bytes -ne ($entries | Measure-Object -Property size -Sum).Sum) {throw 'Run verify.py after compiling.'}
$wasm = Join-Path $source 'scenery\tianfu\zutf\Wasm\TianfuDock.wasm'
$test = Get-Content -Raw -LiteralPath (Join-Path $project 'docs\dock_test.json') | ConvertFrom-Json
if ($report.build.version -ne $manifest.package_version -or $test.moduleSHA256 -ne $report.docking.moduleSHA256 -or
    (Get-FileHash -LiteralPath $wasm -Algorithm SHA256).Hash -ne $test.moduleSHA256 -or
    $test.errors.Count -or $test.checks -ne 664 -or $test.imports.Count -ne 6) {throw 'Airport WASM does not match verified tests.'}
$paths = @('manifest.json','layout.json') + @($entries | ForEach-Object {$_.path})
function Measure-TianfuPackageDigest([string]$root) {
    $all = Get-ChildItem -LiteralPath $root -File -Recurse
    $result = foreach ($f in $all) {
        if ($f.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { throw 'Unexpected link in package folder.' }
        $name = $f.FullName.Substring($root.Length+1).ToLowerInvariant().Replace('\','/')
        $name + '=' + (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash
    }
    return ($result | Sort-Object) -join [Environment]::NewLine
}
$fingerprint = Measure-TianfuPackageDigest $source
if (($fingerprint -split [Environment]::NewLine).Count -ne $paths.Count) {throw 'File list mismatch.'}
$receipt = Join-Path $project 'work\installed.sha256'
$previous = $false
if (Test-Path -LiteralPath $destination) {
    if ((Get-Item -LiteralPath $destination).Attributes -band [System.IO.FileAttributes]::ReparsePoint) {throw 'Refusing to change a linked folder.'}
    $before = Measure-TianfuPackageDigest $destination
    if ($before -ceq $fingerprint) { Write-Output "Already installed and byte-verified at $destination";return }
    if (!(Test-Path -LiteralPath $receipt) -or (Get-Content -LiteralPath $receipt -Raw).TrimEnd() -cne $before) {throw 'An existing or modified package was found. Preserved.'}
    $previous = $true
}
# Stage it outside the simulator package search folders, on the same volume.
$stageRoot = Join-Path $env:LOCALAPPDATA 'Tianfu-ZUTF-LocalBuilds'
$null = New-Item -Path $stageRoot -ItemType Directory -Force
$id = [guid]::NewGuid().ToString('N')
$staged = Join-Path $stageRoot "new-$id"
$backup = Join-Path $stageRoot "previous-$id"
Copy-Item -LiteralPath $source -Destination $staged -Recurse
if ((Measure-TianfuPackageDigest $staged) -cne $fingerprint) {throw 'Copy verification failed.'}
Assert-TianfuSimulatorClosed
if ($previous) {
    $target = (Resolve-Path -LiteralPath $destination).Path
    if ($target -ne $destination -or (Split-Path $target -Parent) -ne $community -or (Split-Path $target -Leaf) -ne $slug) {throw 'Unexpected target path.'}
    Move-Item -LiteralPath $target -Destination $backup
}
try {
    if ((Resolve-Path -LiteralPath $staged).Path -ne $staged -or (Split-Path $staged -Parent) -ne $stageRoot) {throw 'Unexpected staging path.'}
    Move-Item -LiteralPath $staged -Destination $destination
    if ((Measure-TianfuPackageDigest $destination) -cne $fingerprint) {throw 'Installed copy does not match.'}
} catch {
    if ((Test-Path -LiteralPath $destination) -and !(Test-Path -LiteralPath $staged) -and
        (Resolve-Path -LiteralPath $destination).Path -eq $destination -and (Split-Path $destination -Parent) -eq $community -and
        (Split-Path $destination -Leaf) -eq $slug -and !((Get-Item -LiteralPath $destination).Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
        Move-Item -LiteralPath $destination -Destination $staged
    }
    if ($previous -and !(Test-Path -LiteralPath $destination) -and (Resolve-Path -LiteralPath $backup).Path -eq $backup -and (Split-Path $backup -Parent) -eq $stageRoot) {
        Move-Item -LiteralPath $backup -Destination $destination
    }
    throw
}
Set-Content -Encoding UTF8 -LiteralPath $receipt -Value $fingerprint
Write-Output "Installed $($manifest.package_version) to $destination. Verified SHA256 of $($paths.Count) files."
if ($previous) {Write-Output "Previous verified build retained at $backup"}
