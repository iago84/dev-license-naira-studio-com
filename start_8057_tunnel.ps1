<#
    Envoltorio de tunel Cloudflare para license.naira-studio.com (generado por generar_tuneles.ps1).
    Usa launch_dev.ps1 con config.settings.base y puerto canonico 8057.
    Autolocalizable: el repo es $PSScriptRoot.
#>
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$launch = 'F:\TRABAJO\10-ECOSISTEMA\TO WORK ON QUICK\_tools\launch_dev.ps1'
& $launch -Port 8057 -Root $PSScriptRoot -Settings config.settings.base
