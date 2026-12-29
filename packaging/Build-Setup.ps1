[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Compiler,
    [Parameter(Mandatory)][string]$PythonRoot,
    [Parameter(Mandatory)][string]$SitePackages,
    [Parameter(Mandatory)][string]$ToolsDir,
    [string]$ModelCache,
    [string]$OutputDir = (Join-Path $PSScriptRoot '..\dist'),
    [string]$Version = '1.1.0'
)

$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$compilerPath = (Resolve-Path -LiteralPath $Compiler).Path
$python = (Resolve-Path -LiteralPath $PythonRoot).Path
$packages = (Resolve-Path -LiteralPath $SitePackages).Path
$tools = (Resolve-Path -LiteralPath $ToolsDir).Path
$payload = New-Item -ItemType Directory -Path (Join-Path $OutputDir ('payload-' + [Guid]::NewGuid().ToString('N'))) -Force
$release = $payload.Parent.FullName

function Copy-Tree([string]$From, [string]$To, [string[]]$Exclude = @()) {
    $excludedDirs = @('__pycache__') + $Exclude
    & robocopy.exe $From $To /E /MT:8 /R:1 /W:1 /XD @excludedDirs /XF *.pyc /NFL /NDL /NJH /NJS /NP
    if ($LASTEXITCODE -ge 8) { throw "Dosyalar kopyalanamadı: $From" }
}

Copy-Tree $python (Join-Path $payload.FullName 'python') @(
    (Join-Path $python 'Scripts')
    (Join-Path $python 'include')
    (Join-Path $python 'libs')
    (Join-Path $python 'Lib\site-packages')
    (Join-Path $python 'Lib\ensurepip')
    (Join-Path $python 'Lib\idlelib')
    (Join-Path $python 'Lib\venv')
)
Copy-Tree $packages (Join-Path $payload.FullName 'python\Lib\site-packages') @(
    (Get-ChildItem -LiteralPath $packages -Directory | Where-Object Name -Match '^pip($|-.*\.dist-info$)').FullName
    (Get-ChildItem -LiteralPath (Join-Path $packages 'numpy') -Directory -Recurse -Filter 'tests').FullName
    (Join-Path $packages 'onnxruntime\transformers')
    (Join-Path $packages 'onnxruntime\datasets')
)

$definitions = @("/DPayloadDir=$($payload.FullName)", "/DInstallerVersion=$Version")
if ($ModelCache) {
    $model = (Resolve-Path -LiteralPath (Join-Path $ModelCache 'models--Systran--faster-whisper-base')).Path
    Copy-Tree $model (Join-Path $payload.FullName 'modeller\models--Systran--faster-whisper-base')
    $definitions += '/DBundleBaseModel'
}
$toolTarget = New-Item -ItemType Directory -Path (Join-Path $payload.FullName 'araclar')
foreach ($name in @('ffmpeg.exe', 'ffprobe.exe', 'ffplay.exe', 'node.exe')) {
    Copy-Item -LiteralPath (Join-Path $tools $name) -Destination $toolTarget.FullName
}
Get-ChildItem -LiteralPath $tools -File -Filter '*.dll' | Copy-Item -Destination $toolTarget.FullName
$ffmpegLicense = Join-Path $tools 'FFmpeg-LICENSE.txt'
if (Test-Path -LiteralPath $ffmpegLicense) {
    Copy-Item -LiteralPath $ffmpegLicense -Destination $toolTarget.FullName
}
foreach ($name in @('app.py', 'engine.py', 'tools_ui.py')) {
    Copy-Item -LiteralPath (Join-Path $source $name) -Destination $payload.FullName
}

$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$launcher = Join-Path $payload.FullName 'Vidtips.exe'
& $csc /nologo /target:winexe /platform:x64 /optimize+ /reference:System.Windows.Forms.dll "/out:$launcher" (Join-Path $PSScriptRoot 'Launcher.cs')
if ($LASTEXITCODE -ne 0) { throw 'Başlatıcı derlenemedi.' }

$runtime = Join-Path $payload.FullName 'python\python.exe'
& $runtime -E -B -c 'import tkinter, faster_whisper, yt_dlp, numpy, onnxruntime; assert onnxruntime.get_available_providers()'
if ($LASTEXITCODE -ne 0) { throw 'Paketlenen Python bağımlılıkları yüklenemedi.' }
foreach ($name in @('ffmpeg.exe', 'ffprobe.exe', 'ffplay.exe')) {
    & (Join-Path $toolTarget.FullName $name) -version | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Paketlenen araç çalıştırılamadı: $name" }
}

& $compilerPath @definitions "/O$release" (Join-Path $PSScriptRoot 'Setup.iss')
if ($LASTEXITCODE -ne 0) { throw 'Setup.exe derlenemedi.' }
Get-Item -LiteralPath (Join-Path $release 'Setup.exe')
