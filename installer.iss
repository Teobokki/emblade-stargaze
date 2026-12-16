#define MyVer "1.0.0"
[Setup]
AppId={{B5D27E6A-91F3-4C0E-8A47-2E6F9D13C5B8}
AppName=EMBLADE STARGAZE
AppVersion={#MyVer}
AppVerName=EMBLADE STARGAZE {#MyVer}
AppPublisher=EX Inc./HYPERION DIGITAL
AppPublisherURL=https://github.com/Teobokki/emblade-stargaze
AppCopyright=©2026 EX Inc./HYPERION DIGITAL ©2026
VersionInfoVersion={#MyVer}
VersionInfoCompany=EX Inc./HYPERION DIGITAL
VersionInfoCopyright=©2026 EX Inc./HYPERION DIGITAL ©2026
VersionInfoProductName=EMBLADE STARGAZE
VersionInfoDescription=EMBLADE STARGAZE Setup
DefaultDirName={localappdata}\Programs\EMBLADE STARGAZE
DefaultGroupName=EMBLADE STARGAZE
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=EMBLADE-STARGAZE-Setup-{#MyVer}
SetupIconFile=assets\icon.ico
UninstallDisplayIcon={app}\EMBLADE STARGAZE.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=force

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\EMBLADE STARGAZE\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\EMBLADE STARGAZE"; Filename: "{app}\EMBLADE STARGAZE.exe"
Name: "{group}\Uninstall EMBLADE STARGAZE"; Filename: "{uninstallexe}"
Name: "{userdesktop}\EMBLADE STARGAZE"; Filename: "{app}\EMBLADE STARGAZE.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\EMBLADE STARGAZE.exe"; Description: "Launch EMBLADE STARGAZE now"; Flags: nowait postinstall skipifsilent
