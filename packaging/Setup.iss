#ifndef PayloadDir
  #error Specify /DPayloadDir=<path to the staged application>
#endif
#ifndef InstallerVersion
  #define InstallerVersion "1.2.0"
#endif

[Setup]
AppId={{9DD2FC9B-8BB8-4949-865D-B5C9454F2092}
AppName=Vidtips
AppVersion={#InstallerVersion}
DefaultDirName={localappdata}\Programs\Vidtips
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
MinVersion=10.0.22000
OutputBaseFilename=Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\Vidtips.exe
SetupIconFile=Vidtips.ico

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "{#PayloadDir}\Vidtips.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\Vidtips.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\app.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\engine.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\tools_ui.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\python\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#PayloadDir}\araclar\*"; DestDir: "{app}\araclar"; Flags: ignoreversion recursesubdirs createallsubdirs
#ifdef BundleBaseModel
Source: "{#PayloadDir}\modeller\*"; DestDir: "{app}\modeller"; Flags: ignoreversion recursesubdirs createallsubdirs
#endif

[Icons]
Name: "{userdesktop}\Vidtips"; Filename: "{app}\Vidtips.exe"; WorkingDir: "{app}"
Name: "{userprograms}\Vidtips"; Filename: "{app}\Vidtips.exe"; WorkingDir: "{app}"

[Dirs]
Name: "{app}\sonuclar"; Flags: uninsneveruninstall

[InstallDelete]
Type: files; Name: "{userdesktop}\Yerel Video Analizi.lnk"; Check: IsLegacyInstallation
Type: files; Name: "{userprograms}\Yerel Video Analizi.lnk"; Check: IsLegacyInstallation

[Code]
function IsLegacyInstallation: Boolean;
begin
  Result := FileExists(ExpandConstant('{app}\Yerel Video Analizi.exe'));
end;

[Run]
Filename: "{app}\Vidtips.exe"; Description: "{cm:LaunchProgram,Vidtips}"; Flags: nowait postinstall skipifsilent
