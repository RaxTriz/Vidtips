#ifndef PayloadDir
  #error Specify /DPayloadDir=<path to the staged application>
#endif
#ifndef InstallerVersion
  #define InstallerVersion "1.0.1"
#endif

[Setup]
AppId={{9DD2FC9B-8BB8-4949-865D-B5C9454F2092}
AppName=Yerel Video Analizi
AppVersion={#InstallerVersion}
DefaultDirName={localappdata}\Programs\Yerel Video Analizi
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
MinVersion=10.0.22000
OutputBaseFilename=Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\Yerel Video Analizi.exe

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "{#PayloadDir}\Yerel Video Analizi.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\app.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\engine.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\python\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#PayloadDir}\araclar\*"; DestDir: "{app}\araclar"; Flags: ignoreversion recursesubdirs createallsubdirs
#ifdef BundleBaseModel
Source: "{#PayloadDir}\modeller\*"; DestDir: "{app}\modeller"; Flags: ignoreversion recursesubdirs createallsubdirs
#endif

[Icons]
Name: "{userdesktop}\Yerel Video Analizi"; Filename: "{app}\Yerel Video Analizi.exe"; WorkingDir: "{app}"
Name: "{userprograms}\Yerel Video Analizi"; Filename: "{app}\Yerel Video Analizi.exe"; WorkingDir: "{app}"

[Run]
Filename: "{app}\Yerel Video Analizi.exe"; Description: "{cm:LaunchProgram,Yerel Video Analizi}"; Flags: nowait postinstall skipifsilent
