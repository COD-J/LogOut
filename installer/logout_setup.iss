[Setup]
AppName=LogOut
AppVersion=1.0
AppPublisher=LogOut Author
DefaultDirName={autopf}\LogOut
DefaultGroupName=LogOut
OutputBaseFilename=LogOut_Setup
SetupIconFile=..\assets\icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\LogOut.exe

[Files]
Source: "..\dist\LogOut.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\LogOut"; Filename: "{app}\LogOut.exe"
Name: "{userdesktop}\LogOut"; Filename: "{app}\LogOut.exe"

[Run]
Filename: "{app}\LogOut.exe"; Description: "Launch LogOut"; Flags: nowait postinstall skipifsilent
