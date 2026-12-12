#define AppName "Drawing Tablet"
#define AppVersion "0.1.0"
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
Name: "{autoprograms}\Drawing Tablet\Stop Virtual Display"; Filename: "{app}\Stop-DrawingTablet.bat"; WorkingDir: "{app}"
Name: "{autodesktop}\Drawing Tablet"; Filename: "{app}\Start-DrawingTablet.bat"; WorkingDir: "{app}"

[Run]
Filename: "{sys}\pnputil.exe"; Parameters: "/add-driver ""{app}\driver\DrawingTabletDriver.inf"" /install"; StatusMsg: "Installing the virtual display driver..."; Flags: runhidden waituntilterminated; Check: DriverPackagePresent
Filename: "{app}\DrawingTabletDevice.exe"; Parameters: "--background"; StatusMsg: "Starting the virtual display..."; Flags: runhidden nowait
Filename: "{app}\Start-DrawingTablet.bat"; Description: "Launch Drawing Tablet now"; Flags: postinstall nowait skipifsilent

[UninstallRun]
Filename: "{app}\DrawingTabletDevice.exe"; Parameters: "--stop"; Flags: runhidden waituntilterminated
Filename: "{sys}\pnputil.exe"; Parameters: "/delete-driver DrawingTabletDriver.inf /uninstall /force"; Flags: runhidden waituntilterminated; RunOnceId: "RemoveDrawingTabletDriver"

[Code]
function DriverPackagePresent(): Boolean;
begin
  Result := FileExists(ExpandConstant('{app}\driver\DrawingTabletDriver.inf')) and
            FileExists(ExpandConstant('{app}\driver\DrawingTabletDriver.cat')) and
            FileExists(ExpandConstant('{app}\driver\DrawingTabletDriver.dll'));
end;
