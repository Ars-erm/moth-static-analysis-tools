param(
    [Parameter(Mandatory = $true)]
    [string]$Sample
)

$scriptDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()

python "$scriptDirectory\show_passport_console.py" $Sample

$signature = Get-AuthenticodeSignature -LiteralPath $Sample
Write-Host "Цифровая подпись      : $($signature.Status)"
if ($signature.Status -eq 'NotSigned') {
    Write-Host 'Заключение            : файл не имеет цифровой подписи'
}
