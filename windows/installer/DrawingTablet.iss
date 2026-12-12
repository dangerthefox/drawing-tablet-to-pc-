#define AppName "Drawing Tablet"
#define AppVersion "0.2.0"
#define AppPublisher "Drawing Tablet Project"
#define AppExe "DrawingTabletReceiver.exe"

[Setup]
AppId={{D74A5A81-7E8E-4A25-97F8-1B42D130A521}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\Drawing Tablet
DefaultGroupName={#AppName}
OutputDir=..\..\dist
OutputBaseFilename=DrawingTablet-Setup
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
PrivilegesRequired=admin
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupLogging=yes

[Files]
Source: "..\..\dist\package\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Drawing Tablet\Start Drawing Tablet"; Filename: "{app}\Start-DrawingTablet.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\Drawing Tablet\Stop Drawing Tablet"; Filename: "{app}\Stop-DrawingTablet.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\Drawing Tablet\Setup USB"; Filename: "{app}\Setup-USB.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\Drawing Tablet\Remove USB Forwarding"; Filename: "{app}\Remove-USB.bat"; WorkingDir: "{app}"
Name: "{autodesktop}\Drawing Tablet"; Filename: "{app}\Start-DrawingTablet.bat"; WorkingDir: "{app}"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Configure-Firewall.ps1"""; StatusMsg: "Configuring Windows Firewall..."; Flags: runhidden waituntilterminated

[UninstallRun]
Filename: "{sys}\cmd.exe"; Parameters: "/c ""{app}\Stop-DrawingTablet.bat"""; Flags: runhidden waituntilterminated
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Remove-Firewall.ps1"""; Flags: runhidden waituntilterminated
