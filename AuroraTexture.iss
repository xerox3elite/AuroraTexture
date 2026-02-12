; Script d'installation AuroraTexture (AuroraTexture.iss) - version française améliorée

[Setup]
AppName=AuroraTexture
AppVersion=1.0.0
AppPublisher=XeRoX
; Installation dans Program Files (requiert privilèges administrateur)
DefaultDirName={commonpf}\AuroraTexture
DefaultGroupName=AuroraTexture
OutputDir=dist_installer
OutputBaseFilename=AuroraTexture-Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
CreateUninstallRegKey=yes
UninstallDisplayIcon={app}\AuroraTexture.exe

; Fermer automatiquement les applications qui utilisent des fichiers à remplacer
CloseApplications=yes
; Tenter de relancer automatiquement les applications fermées après installation
RestartApplications=yes

[Languages]
Name: "francais"; MessagesFile: "compiler:Default.isl"

[Files]
; Exécutable généré par PyInstaller
; Flags: ignoreversion ; restartreplace permet de remplacer au redémarrage si nécessaire
Source: "dist\AuroraTexture.exe"; DestDir: "{app}"; Flags: ignoreversion restartreplace
; Documentation et licence
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE.md"; DestDir: "{app}"; Flags: ignoreversion
; Pour inclure des ressources supplémentaires (icônes, assets), décommente et adaptez :
; Source: "resources\*"; DestDir: "{app}\resources"; Flags: recursesubdirs ignoreversion

[Icons]
; Raccourci dans le menu Démarrer (dossier AuroraTexture)
Name: "{group}\AuroraTexture"; Filename: "{app}\AuroraTexture.exe"; WorkingDir: "{app}"
; Raccourci sur le bureau (optionnel, contrôlé par la tâche "desktopicon")
Name: "{commondesktop}\AuroraTexture"; Filename: "{app}\AuroraTexture.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
; Tâche optionnelle pour créer une icône sur le bureau (non cochée par défaut)
Name: desktopicon; Description: "Créer un raccourci sur le bureau"; GroupDescription: "Icônes supplémentaires :"; Flags: unchecked

[Run]
; Proposer de lancer l'application après l'installation
Filename: "{app}\AuroraTexture.exe"; Description: "Lancer AuroraTexture"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Supprimer le dossier de logs créé par l'application lors de la désinstallation (tentative)
Type: filesandordirs; Name: "{app}\logs"