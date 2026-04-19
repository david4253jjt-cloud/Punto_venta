[Setup]
AppName=Inventario Ventas
AppVersion=1.0
DefaultDirName={pf}\InventarioVentas
DefaultGroupName=Inventario Ventas
OutputDir=.
OutputBaseFilename=InventarioVentasInstaller
Compression=lzma
SolidCompression=yes

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "build\InventarioVentas\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Inventario Ventas"; Filename: "{app}\InventarioVentas.exe"
Name: "{commondesktop}\Inventario Ventas"; Filename: "{app}\InventarioVentas.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\InventarioVentas.exe"; Description: "{cm:LaunchProgram,Inventario Ventas}"; Flags: nowait postinstall skipifsilent