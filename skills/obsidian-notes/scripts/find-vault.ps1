# Print the absolute path of the user's Obsidian vault (Windows).
#
# Lookup order:
#   1. $env:OBSIDIAN_VAULT (must be an existing directory; no fallback if it is not)
#   2. Obsidian's own vault registry (%APPDATA%\obsidian\obsidian.json), matched by vault name
#   3. The official Obsidian CLI: obsidian vault=<name> vault info=path
#
# The vault name defaults to "obsidian-vault" and can be overridden with
# $env:OBSIDIAN_VAULT_NAME. Obsidian names a vault after its folder.
#
# Output: the vault path on stdout, the lookup source on stderr.
# Exit codes: 0 found, 1 not found, 2 ambiguous or misconfigured.
# Compatible with Windows PowerShell 5.1 and PowerShell 7.

$ErrorActionPreference = 'Stop'

$Name = if ($env:OBSIDIAN_VAULT_NAME) { $env:OBSIDIAN_VAULT_NAME } else { 'obsidian-vault' }

function Say([string]$Message) {
    [Console]::Error.WriteLine("find-vault: $Message")
}

$CliTimeout = 10
if ($env:OBSIDIAN_CLI_TIMEOUT) {
    if ($env:OBSIDIAN_CLI_TIMEOUT -notmatch '^[0-9]{1,3}$') {
        Say "OBSIDIAN_CLI_TIMEOUT must be 0 to 999 seconds, got '$($env:OBSIDIAN_CLI_TIMEOUT)'."
        exit 2
    }
    $CliTimeout = [int]$env:OBSIDIAN_CLI_TIMEOUT
}

function Found([string]$Source, [string]$Path) {
    Say "vault found via $Source"
    Write-Output $Path
    exit 0
}

# 1. Explicit override.
if ($env:OBSIDIAN_VAULT) {
    if (Test-Path -LiteralPath $env:OBSIDIAN_VAULT -PathType Container) {
        Found 'OBSIDIAN_VAULT' (Resolve-Path -LiteralPath $env:OBSIDIAN_VAULT).ProviderPath
    }
    Say "OBSIDIAN_VAULT is set to '$($env:OBSIDIAN_VAULT)', which is not a directory."
    Say 'Fix or unset OBSIDIAN_VAULT; no other lookup is attempted.'
    exit 2
}

# 2. Obsidian's vault registry.
$registries = @()
if ($env:APPDATA) { $registries += (Join-Path $env:APPDATA 'obsidian\obsidian.json') }

foreach ($registry in $registries) {
    if (-not (Test-Path -LiteralPath $registry -PathType Leaf)) { continue }
    try {
        $json = Get-Content -LiteralPath $registry -Raw -Encoding UTF8 | ConvertFrom-Json
    } catch {
        Say "could not parse $registry"
        continue
    }
    if (-not $json.vaults) { continue }
    $hits = @()
    foreach ($entry in $json.vaults.PSObject.Properties) {
        $vaultPath = [string]$entry.Value.path
        if (-not $vaultPath) { continue }
        if ((Split-Path -Leaf $vaultPath) -ne $Name) { continue }
        if (-not (Test-Path -LiteralPath $vaultPath -PathType Container)) { continue }
        $hits += $vaultPath
    }
    if ($hits.Count -eq 1) { Found $registry $hits[0] }
    if ($hits.Count -gt 1) {
        Say "more than one vault named '$Name' in ${registry}:"
        foreach ($m in $hits) { Say "  $m" }
        Say 'set OBSIDIAN_VAULT to the one you want.'
        exit 2
    }
}

# 3. Official Obsidian CLI (needs the app running and the CLI setting enabled).
$cli = Get-Command obsidian -ErrorAction SilentlyContinue
if ($cli) {
    $out = [System.IO.Path]::GetTempFileName()
    $err = [System.IO.Path]::GetTempFileName()
    $cliPath = $null
    try {
        # Start-Process joins ArgumentList with spaces, so quote the selector
        # explicitly; vault names may contain spaces.
        $selector = '"vault=' + ($Name -replace '"', '\"') + '"'
        $proc = Start-Process -FilePath $cli.Source `
            -ArgumentList "$selector vault info=path" `
            -NoNewWindow -PassThru `
            -RedirectStandardOutput $out -RedirectStandardError $err
        $null = $proc.Handle  # keeps ExitCode readable after the process exits
        if (-not $proc.WaitForExit($CliTimeout * 1000)) {
            try { $proc.Kill() } catch { }
            Say "obsidian CLI did not answer within ${CliTimeout}s."
        } elseif ($proc.ExitCode -eq 0) {
            $line = Get-Content -LiteralPath $out -TotalCount 1 -ErrorAction SilentlyContinue
            if ($line) {
                $line = $line.Trim()
                if (Test-Path -LiteralPath $line -PathType Container) { $cliPath = $line }
            }
        }
    } catch {
        Say "obsidian CLI failed: $($_.Exception.Message)"
    } finally {
        Remove-Item -LiteralPath $out, $err -ErrorAction SilentlyContinue
    }
    if ($cliPath) { Found 'obsidian CLI' $cliPath }
}

Say "no Obsidian vault named '$Name' was found."
Say 'Set OBSIDIAN_VAULT to the vault''s absolute path, or OBSIDIAN_VAULT_NAME'
Say 'if the vault folder has a different name.'
exit 1
