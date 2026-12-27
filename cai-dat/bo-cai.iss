; Tạo bộ cài gửi khách. Chạy qua dong-goi.bat (truyền vào AppVersion, Nguon, BieuTuong), không mở bằng tay.
#define AppName "Quản lý quân số và chế độ"
#define ExeName "QuanLyCheDoNgayTuan"

[Setup]
AppId={{B2F4D0A7-51C9-4E3B-8D26-7A90C1E4F358}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={autopf}\{#ExeName}
DisableProgramGroupPage=yes
; Cài cho người dùng đang đăng nhập nên không cần quyền quản trị.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputBaseFilename=CaiDat-{#ExeName}-{#AppVersion}
SetupIconFile={#BieuTuong}
UninstallDisplayIcon={app}\{#ExeName}.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; Phần mềm đang mở thì nhắc đóng trước khi cài đè.
CloseApplications=yes

[Languages]
Name: "vi"; MessagesFile: "Vietnamese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Bản mới thay hẳn bản cũ. Dữ liệu của người dùng nằm ở thư mục khác, không bị đụng tới.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#Nguon}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#ExeName}.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#ExeName}.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\{#ExeName}.exe"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
