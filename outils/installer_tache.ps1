# Demarrage automatique de l'application sur un serveur (tache planifiee au demarrage).
# Usage (administrateur) : powershell -ExecutionPolicy Bypass -File installer_tache.ps1 -Dossier D:\afi-agent -Compte "AFI\svc-marches"
param(
    [Parameter(Mandatory = $true)][string]$Dossier,
    [Parameter(Mandatory = $true)][string]$Compte
)
$python = Join-Path $Dossier "venv\Scripts\python.exe"
$lanceur = Join-Path $Dossier "app\lancer.py"
if (-not (Test-Path $python)) { throw "Python introuvable : $python" }
if (-not (Test-Path $lanceur)) { throw "Lanceur introuvable : $lanceur" }
$action = New-ScheduledTaskAction -Execute $python -Argument "-X utf8 `"$lanceur`"" -WorkingDirectory (Join-Path $Dossier "app")
$declencheur = New-ScheduledTaskTrigger -AtStartup
$reglages = New-ScheduledTaskSettingsSet -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero)
$motdepasse = Read-Host -AsSecureString "Mot de passe du compte $Compte"
$clair = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($motdepasse))
Register-ScheduledTask -TaskName "AFI marches publics" -Action $action -Trigger $declencheur -Settings $reglages `
    -User $Compte -Password $clair -RunLevel Limited -Force | Out-Null
Write-Host "Tache 'AFI marches publics' creee : l'application demarrera avec le serveur."
