[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Compiler,
    [Parameter(Mandatory)][string]$PythonRoot,
    [Parameter(Mandatory)][string]$SitePackages,
    [Parameter(Mandatory)][string]$ToolsDir,
    [string]$ModelCache,
    [string]$OutputDir = (Join-Path $PSScriptRoot '..\dist'),
    [string]$Version = '1.2.1'
)

$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$compilerPath = (Resolve-Path -LiteralPath $Compiler).Path
$python = (Resolve-Path -LiteralPath $PythonRoot).Path
$packages = (Resolve-Path -LiteralPath $SitePackages).Path
$tools = (Resolve-Path -LiteralPath $ToolsDir).Path
$payload = New-Item -ItemType Directory -Path (Join-Path $OutputDir ('payload-' + [Guid]::NewGuid().ToString('N'))) -Force
$release = $payload.Parent.FullName

function Copy-Tree([string]$From, [string]$To, [string[]]$Exclude = @(), [string[]]$Files = @()) {
    $excludedDirs = @('__pycache__') + $Exclude
    $excludedFiles = @('*.pyc', '*.pdb', '*.lib', '*.a', '*.h', '*.hpp', '*.pxd') + $Files
    & robocopy.exe $From $To /E /MT:8 /R:1 /W:1 /XD @excludedDirs /XF @excludedFiles /NFL /NDL /NJH /NJS /NP
    if ($LASTEXITCODE -ge 8) { throw "Dosyalar kopyalanamadı: $From" }
}

$runtimeDir = New-Item -ItemType Directory -Path (Join-Path $payload.FullName 'python')
foreach ($name in @('python.exe', 'pythonw.exe', 'python3.dll', 'LICENSE.txt')) {
    Copy-Item -LiteralPath (Join-Path $python $name) -Destination $runtimeDir.FullName
}
Get-ChildItem -LiteralPath $python -File | Where-Object Name -Match '^(python\d{2,3}|vcruntime\d+(_\d+)?)\.dll$' |
    Copy-Item -Destination $runtimeDir.FullName
Copy-Tree (Join-Path $python 'DLLs') (Join-Path $runtimeDir.FullName 'DLLs')
Copy-Tree (Join-Path $python 'tcl') (Join-Path $runtimeDir.FullName 'tcl') @('nmake', 'demos') @('tclConfig.sh', 'tclooConfig.sh')
Copy-Tree (Join-Path $python 'Lib') (Join-Path $runtimeDir.FullName 'Lib') @(
    (Join-Path $python 'Lib\site-packages')
    (Join-Path $python 'Lib\ensurepip')
    (Join-Path $python 'Lib\idlelib')
    (Join-Path $python 'Lib\venv')
    (Join-Path $python 'Lib\turtledemo')
    (Join-Path $python 'Lib\test')
    (Join-Path $python 'Lib\pydoc_data')
) @('this.py', 'antigravity.py', 'turtle.py')
Copy-Tree $packages (Join-Path $payload.FullName 'python\Lib\site-packages') @(
    (Get-ChildItem -LiteralPath $packages -Directory | Where-Object Name -Match '^pip($|-.*\.dist-info$)').FullName
    (Get-ChildItem -LiteralPath (Join-Path $packages 'numpy') -Directory -Recurse -Filter 'tests').FullName
    (Join-Path $packages 'onnxruntime\transformers')
    (Join-Path $packages 'onnxruntime\datasets')
    (Join-Path $packages 'numpy\f2py')
    (Join-Path $packages 'numpy\_core\include')
    (Join-Path $packages 'onnxruntime\tools')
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
$ffmpegLibraries = '^(avcodec|avdevice|avfilter|avformat|avutil|swresample|swscale|postproc)-\d+\.dll$'
Get-ChildItem -LiteralPath $tools -File | Where-Object Name -Match $ffmpegLibraries |
    Copy-Item -Destination $toolTarget.FullName
$ffmpegLicense = Join-Path $tools 'FFmpeg-LICENSE.txt'
if (Test-Path -LiteralPath $ffmpegLicense) {
    Copy-Item -LiteralPath $ffmpegLicense -Destination $toolTarget.FullName
}
foreach ($name in @('app.py', 'engine.py', 'tools_ui.py')) {
    Copy-Item -LiteralPath (Join-Path $source $name) -Destination $payload.FullName
}

$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$launcher = Join-Path $payload.FullName 'Vidtips.exe'
$icon = Join-Path $PSScriptRoot 'Vidtips.ico'
Copy-Item -LiteralPath $icon -Destination $payload.FullName
& $csc /nologo /target:winexe /platform:x64 /optimize+ /reference:System.Windows.Forms.dll "/win32icon:$icon" "/out:$launcher" (Join-Path $PSScriptRoot 'Launcher.cs')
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
