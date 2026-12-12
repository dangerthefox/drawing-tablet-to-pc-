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
Name: "{autoprograms}\Drawing Tablet\Setup USB"; Filename: "{app}\Setup-USB.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\Drawing Tablet\Remove USB Forwarding"; Filename: "{app}\Remove-USB.bat"; WorkingDir: "{app}"
Name: "{autodesktop}\Drawing Tablet"; Filename: "{app}\Start-DrawingTablet.bat"; WorkingDir: "{app}"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Configure-Firewall.ps1"""; StatusMsg: "Configuring Windows Firewall..."; Flags: runhidden waituntilterminated

[UninstallRun]
Filename: "{sys}\cmd.exe"; Parameters: "/c ""{app}\Stop-DrawingTablet.bat"""; Flags: runhidden waituntilterminated
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Remove-Firewall.ps1"""; Flags: runhidden waituntilterminated
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\Uninstall-Driver.ps1"""; Flags: runhidden waituntilterminated

[Code]
var
  TestModePage: TInputOptionWizardPage;

procedure InitializeWizard;
begin
  TestModePage := CreateInputOptionPage(wpSelectTasks,
    'Virtual display driver', 'Choose driver installation mode',
    'The driver is test-signed for development. Production Windows driver signing is not configured.',
    False, False);
  TestModePage.Add('Enable Windows test-signing mode and install the virtual display driver (requires Secure Boot to be off and a Windows restart).');
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ResultCode: Integer;
  ScriptPath: String;
begin
  if (CurStep = ssPostInstall) and TestModePage.Values[0] then
  begin
    ScriptPath := ExpandConstant('{app}\Prepare-TestDriver.ps1');
    if not Exec('powershell.exe',
      '-NoProfile -ExecutionPolicy Bypass -File "' + ScriptPath + '"',
      ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated, ResultCode) then
      RaiseException('Could not launch the driver preparation script.');
    if ResultCode <> 0 then
      RaiseException('Driver preparation failed. See the setup log for details.');
    MsgBox('Windows test-signing has been enabled. Restart Windows to finish installing the virtual display driver. This development mode reduces driver-signature security. Secure Boot must remain disabled while test-signing is enabled.', mbInformation, MB_OK);
  end;
end;
