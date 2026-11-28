; Lumen – Windows-Installer (Inno Setup 6)
; Wird automatisch auf GitHub gebaut (.github/workflows/release.yml).
; Lokal: Installer_bauen.bat

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\dist\Lumen"
#endif

#define AppName "Lumen"
#define AppExe "Lumen.exe"
#define AppUrl "https://github.com/glegnarofficial/lumen"

[Setup]
AppId={{6C3F2A91-4E7B-4D1C-9A55-1F0E8B2D7C40}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Glegnar
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}/issues
AppUpdatesURL={#AppUrl}/releases
VersionInfoVersion={#AppVersion}
VersionInfoDescription=Lumen – Spiele-Launcher Setup
; Pro Benutzer installieren: keine Admin-Rechte nötig, Lumen kann sich selbst aktualisieren
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
DisableDirPage=auto
DisableReadyPage=yes
UsePreviousAppDir=yes
UsePreviousTasks=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=Lumen-Setup
SetupIconFile=..\assets\lumen.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
WizardStyle=modern
WizardSizePercent=110
WizardImageFile=wizard.bmp,wizard@2x.bmp
WizardSmallImageFile=wizard_small.bmp,wizard_small@2x.bmp
Compression=lzma2/ultra64
SolidCompression=yes
CloseApplications=force
RestartApplications=no
ShowLanguageDialog=auto

[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
de.DesktopIcon=Verknüpfung auf dem &Desktop
de.Autostart=Mit &Windows starten (im Hintergrund)
de.Extras=Zusätzlich:
de.WebView2=Microsoft WebView2 wird installiert (wird für die Oberfläche gebraucht) …
de.Launch=Lumen jetzt starten
de.DeleteData=Sollen auch deine Lumen-Daten gelöscht werden?%n%n(Bibliothek, Favoriten, Wunschliste, eigene Cover und Einstellungen)%n%nWähle „Nein“, wenn du Lumen später wieder installieren willst.
en.DesktopIcon=Create a &desktop shortcut
en.Autostart=Start with &Windows (in the background)
en.Extras=Additional:
en.WebView2=Installing Microsoft WebView2 (needed for the interface) …
en.Launch=Launch Lumen now
en.DeleteData=Also delete your Lumen data?%n%n(library, favourites, wishlist, custom covers and settings)

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; GroupDescription: "{cm:Extras}"
Name: "autostart"; Description: "{cm:Autostart}"; GroupDescription: "{cm:Extras}"; Flags: unchecked

[InstallDelete]
; Reste älterer Versionen entfernen, damit keine veralteten Bibliotheken liegen bleiben
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "MicrosoftEdgeWebview2Setup.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall skipifsourcedoesntexist; Check: NeedsWebView2

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"; AppUserModelID: "Glegnar.Lumen"
Name: "{group}\{#AppName} deinstallieren"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon; AppUserModelID: "Glegnar.Lumen"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Lumen"; ValueData: """{app}\{#AppExe}"" --minimized"; Tasks: autostart; Flags: uninsdeletevalue

[Run]
Filename: "{tmp}\MicrosoftEdgeWebview2Setup.exe"; Parameters: "/silent /install"; StatusMsg: "{cm:WebView2}"; Flags: waituntilterminated skipifdoesntexist; Check: NeedsWebView2
; normale Installation: Häkchen „Lumen starten“ auf der letzten Seite
Filename: "{app}\{#AppExe}"; Description: "{cm:Launch}"; Flags: nowait postinstall skipifsilent
; Update aus Lumen heraus (still): danach automatisch neu starten
Filename: "{app}\{#AppExe}"; Parameters: "--after-update"; Flags: nowait; Check: Relaunch

[UninstallRun]
Filename: "{cmd}"; Parameters: "/c taskkill /f /im {#AppExe}"; Flags: runhidden; RunOnceId: "KillLumen"

[Code]
const
  WV2_KEY = 'Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';

function HasWV2(Root: Integer; Key: String): Boolean;
var
  V: String;
begin
  Result := RegQueryStringValue(Root, Key, 'pv', V) and (V <> '') and (V <> '0.0.0.0');
end;

function NeedsWebView2: Boolean;
begin
  Result := not (HasWV2(HKLM, 'SOFTWARE\WOW6432Node\' + WV2_KEY) or
                 HasWV2(HKLM, 'SOFTWARE\' + WV2_KEY) or
                 HasWV2(HKCU, 'Software\' + WV2_KEY));
end;

function Relaunch: Boolean;
begin
  Result := WizardSilent and (ExpandConstant('{param:RELAUNCH|0}') = '1');
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    { Autostart-Eintrag entfernen, auch wenn er in Lumen selbst eingeschaltet wurde }
    RegDeleteValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'Lumen');
    DataDir := ExpandConstant('{userappdata}\Lumen');
    if DirExists(DataDir) and not UninstallSilent then
      if MsgBox(CustomMessage('DeleteData'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(DataDir, True, True, True);
  end;
end;
