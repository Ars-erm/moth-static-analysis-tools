param(
    [Parameter(Mandatory = $true)]
    [string]$LabData
)

$scriptDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()

python "$scriptDirectory\show_url_recovery_console.py" $LabData
