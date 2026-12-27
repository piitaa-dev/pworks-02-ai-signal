<#
==============================================================================
 P / WORKS 02 — Envoi Plug & Play USB-C pour Windows 10/11 (Dell Pro 16")
 ZÉRO Python, ZÉRO installation, ZÉRO droits admin, ZÉRO script en tâche de fond !
==============================================================================
 Utilise PowerShell natif + .NET (System.IO.Ports.SerialPort) déjà intégrés à
 Windows pour détecter l'ESP32-C3 (Vendor ID officiel Espressif VID_303A) et
 lui envoyer directement "CLAUDE:RED", "AGY:ORANGE", "CODEX:GREEN", etc.

 Modes supportés :
   powershell -NoProfile -ExecutionPolicy Bypass -File pworks_send.ps1 -Mode direct -Arg "CLAUDE:RED"
   powershell -NoProfile -ExecutionPolicy Bypass -File pworks_send.ps1 -Mode claude -Arg "RED"
   powershell -NoProfile -ExecutionPolicy Bypass -File pworks_send.ps1 -Mode antigravity
   powershell -NoProfile -ExecutionPolicy Bypass -File pworks_send.ps1 -Mode codex -Arg "<json>"
==============================================================================
#>

param(
    [ValidateSet("direct", "claude", "antigravity", "codex")]
    [string]$Mode = "direct",
    [string]$Arg = ""
)

$ErrorActionPreference = "SilentlyContinue"

function Read-StdinSafe {
    try {
        if ([Console]::IsInputRedirected) {
            return [Console]::In.ReadToEnd()
        }
    } catch {}
    return ""
}

# 1. Traduction de l'événement en commande "AGENT:COLOR"
$Cmd = ""
switch ($Mode) {
    "direct" {
        $Cmd = $Arg
    }
    "claude" {
        if ($Arg) {
            $Cmd = "CLAUDE:$($Arg.ToUpper())"
        } else {
            $raw = Read-StdinSafe
            if ($raw -match "PermissionRequest|permission_prompt|elicitation_dialog") { $Cmd = "CLAUDE:ORANGE" }
            elseif ($raw -match "Stop|SessionEnd")                                  { $Cmd = "CLAUDE:GREEN" }
            elseif ($raw -match "UserPromptSubmit|PreToolUse|PostToolUse")          { $Cmd = "CLAUDE:RED" }
        }
    }
    "antigravity" {
        $raw = Read-StdinSafe
        if ($raw -match '"PreToolUse"' -and $raw -match "ask_question|ask_custom_permission")      { $Cmd = "AGY:ORANGE" }
        elseif ($raw -match '"PostToolUse"' -and $raw -match "ask_question|ask_custom_permission") { $Cmd = "AGY:RED" }
        elseif ($raw -match '"SessionStart"|"Stop"')                                               { $Cmd = "AGY:GREEN" }
        elseif ($raw -match '"PreInvocation"')                                                     { $Cmd = "AGY:RED" }
    }
    "codex" {
        $raw = if ($Arg) { $Arg } else { Read-StdinSafe }
        if ($raw -match "approval|permission|input") { $Cmd = "CODEX:ORANGE" }
        elseif ($raw -match "complete|done|stop")    { $Cmd = "CODEX:GREEN" }
        elseif ($raw -match "start|turn")            { $Cmd = "CODEX:RED" }
    }
}

# 2. Détection auto du port COM de l'ESP32-C3 (VID_303A = Espressif) + cache rapide
function Find-PWorksComPort {
    $cacheFile = Join-Path $env:TEMP "pworks02_com_port.txt"
    $avail = [System.IO.Ports.SerialPort]::GetPortNames()

    if (Test-Path $cacheFile) {
        $cached = (Get-Content $cacheFile -Raw).Trim()
        if ($cached -and ($avail -contains $cached)) {
            return $cached
        }
    }

    # Recherche directe par identifiant USB officiel Espressif (VID_303A) — ultra-rapide !
    try {
        $dev = Get-CimInstance Win32_PnPEntity | Where-Object {
            $_.PNPDeviceID -match "VID_303A" -and $_.Name -match "\(COM(\d+)\)"
        } | Select-Object -First 1
        if ($dev -and ($dev.Name -match "\((COM\d+)\)")) {
            $com = $Matches[1]
            Set-Content -Path $cacheFile -Value $com -NoNewline
            return $com
        }
    } catch {}

    # Repli : envoie PING sur chaque port COM disponible
    foreach ($p in $avail) {
        try {
            $sp = New-Object System.IO.Ports.SerialPort $p, 115200, "None", 8, "One"
            $sp.DtrEnable = $false
            $sp.RtsEnable = $false
            $sp.ReadTimeout = 300
            $sp.WriteTimeout = 300
            $sp.Open()
            $sp.DiscardInBuffer()
            $sp.WriteLine("PING")
            $resp = $sp.ReadLine()
            $sp.Close()
            if ($resp -match "PONG PWORKS-02") {
                Set-Content -Path $cacheFile -Value $p -NoNewline
                return $p
            }
        } catch {
            if ($sp -and $sp.IsOpen) { $sp.Close() }
        }
    }
    return $null
}

# 3. Envoi direct (DtrEnable=$false / RtsEnable=$false -> zéro redémarrage de l'ESP32 !)
if ($Cmd) {
    try {
        $portName = Find-PWorksComPort
        if ($portName) {
            $sp = New-Object System.IO.Ports.SerialPort $portName, 115200, "None", 8, "One"
            $sp.DtrEnable = $false
            $sp.RtsEnable = $false
            $sp.WriteTimeout = 300
            $sp.Open()
            $sp.WriteLine($Cmd)
            $sp.Close()
        }
    } catch {
        # Fail-open : si le boîtier est débranché, on ignore silencieusement
        if ($sp -and $sp.IsOpen) { $sp.Close() }
    }
}

# Contrat strict Antigravity : toujours émettre "{}" sur stdout
if ($Mode -eq "antigravity") {
    Write-Output "{}"
}

exit 0
