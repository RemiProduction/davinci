; ============================================================
; DaVinci Collab — Script Inno Setup
; Génère un installateur Windows (.exe) professionnel
;
; Pré-requis : Inno Setup 6+ (https://jrsoftware.org/isdl.php)
; Compiler : iscc davinci_collab_setup.iss
; ============================================================

#define MyAppName      "DaVinci Collab Agent"
#define MyAppVersion   "1.0.0"
#define MyAppPublisher "DaVinci Collab"
#define MyAppURL       "https://github.com/votre-repo/davinci-collab"
#define MyAppExeName   "DaVinciCollabAgent.exe"
#define MyAppDescription "Agent de collaboration temps réel pour DaVinci Resolve"

[Setup]
AppId={{F3A2B1C4-8D5E-4F6A-9B2C-1D3E5F7A8B9C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\DaVinciCollab
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=LICENSE.txt
OutputDir=installer_output
OutputBaseFilename=DaVinciCollab_Setup_v{#MyAppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
; Couleurs personnalisées
WizardSizePercent=120
DisableProgramGroupPage=no
; Icône de l'installateur
; SetupIconFile=icon.ico
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}
VersionInfoVersion={#MyAppVersion}
VersionInfoDescription={#MyAppDescription}
VersionInfoCompany={#MyAppPublisher}

[Languages]
Name: "french";     MessagesFile: "compiler:Languages\French.isl"
Name: "english";    MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "startupicon"; Description: "Lancer automatiquement au démarrage de Windows"; GroupDescription: "Options de démarrage"; Flags: unchecked

[Files]
; L'exécutable principal (généré par PyInstaller)
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; Fichier README
Source: "README.md";          DestDir: "{app}"; Flags: ignoreversion isreadme

; Fichier LICENSE (créez-en un ou supprimez cette ligne et LicenseFile= ci-dessus)
Source: "LICENSE.txt";           DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Menu Démarrer
Name: "{group}\{#MyAppName}";          Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Désinstaller {#MyAppName}"; Filename: "{uninstallexe}"

; Bureau (si la tâche est cochée)
Name: "{autodesktop}\{#MyAppName}";    Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
; Démarrage automatique (si la tâche est cochée)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "DaVinciCollabAgent"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletevalue; Tasks: startupicon

[Run]
; Proposer de lancer l'agent après installation
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; Fermer l'agent avant désinstallation
Filename: "taskkill.exe"; Parameters: "/f /im {#MyAppExeName}"; Flags: runhidden; RunOnceId: "KillAgent"

[Code]
// ── Vérification de DaVinci Resolve au démarrage de l'installation ──────────
function IsDaVinciInstalled(): Boolean;
var
  ResolveDir: String;
begin
  Result := False;
  // Chemin classique de DaVinci Resolve Studio sur Windows
  ResolveDir := 'C:\Program Files\Blackmagic Design\DaVinci Resolve\';
  if DirExists(ResolveDir) then
    Result := True;
end;

procedure InitializeWizard();
begin
  if not IsDaVinciInstalled() then
  begin
    MsgBox(
      '⚠️  DaVinci Resolve n''a pas été détecté sur cet ordinateur.' + #13#10 + #13#10 +
      'L''agent nécessite DaVinci Resolve Studio (version payante) pour' + #13#10 +
      'synchroniser la timeline. Sans lui, il fonctionnera en mode DÉMO.' + #13#10 + #13#10 +
      'L''installation va continuer normalement.',
      mbInformation, MB_OK
    );
  end;
end;
