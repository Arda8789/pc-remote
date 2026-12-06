; v8.2: çalışma ortamı 2 (uygulama penceresi: pywebview)
; TactPad · PC Remote — Windows kurulum dosyası (Inno Setup 6)
; Derleme: ISCC.exe /DAppVer=8.0.0 installer\tactpad.iss   (önce PyInstaller ile dist\TactPad oluşturulur)
#ifndef AppVer
  #define AppVer "8.0.0"
#endif

[Setup]
AppId={{6C1C2F2E-4D7B-4B54-9C3A-7A1D5E2B9F10}
AppName=TactPad - PC Remote
AppVersion={#AppVer}
AppVerName=TactPad - PC Remote {#AppVer}
AppPublisher=TactPad
AppPublisherURL=https://github.com/Arda8789/pc-remote
DefaultDirName={autopf}\TactPad
DefaultGroupName=TactPad
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=TactPad-Setup
SetupIconFile=tactpad.ico
UninstallDisplayIcon={app}\TactPad.exe
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
AppMutex=TactPadPCRemote
CloseApplications=force

[Languages]
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "..\dist\TactPad\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\drivers\ViGEmBus_Setup_x64.msi"; DestDir: "{tmp}"; Flags: deleteafterinstall
Source: "..\drivers\vJoySetup.exe"; DestDir: "{tmp}"; Flags: deleteafterinstall

[Icons]
Name: "{autodesktop}\TactPad - PC Remote"; Filename: "{app}\TactPad.exe"; IconFilename: "{app}\TactPad.exe"
Name: "{group}\TactPad - PC Remote"; Filename: "{app}\TactPad.exe"
Name: "{group}\TactPad'i kaldır"; Filename: "{uninstallexe}"

[Run]
; Sanal kol sürücüsü (Xbox / PlayStation)
Filename: "msiexec.exe"; Parameters: "/i ""{tmp}\ViGEmBus_Setup_x64.msi"" /qn /norestart"; StatusMsg: "Sanal kol sürücüsü kuruluyor…"; Flags: runhidden waituntilterminated; Check: NeedViGEm
; Sanal direksiyon sürücüsü (vJoy) ve cihaz 1-2 yapılandırması
Filename: "{tmp}\vJoySetup.exe"; Parameters: "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART"; StatusMsg: "Direksiyon sürücüsü (vJoy) kuruluyor…"; Flags: waituntilterminated; Check: NeedVJoy
Filename: "{commonpf64}\vJoy\x64\vJoyConfig.exe"; Parameters: "1 -f -a x y z rx ry rz sl0 sl1 -b 32"; StatusMsg: "Direksiyon yapılandırılıyor…"; Flags: runhidden waituntilterminated skipifdoesntexist
Filename: "{commonpf64}\vJoy\x64\vJoyConfig.exe"; Parameters: "2 -f -a x y z rx ry rz sl0 sl1 -b 32"; Flags: runhidden waituntilterminated skipifdoesntexist
; Güvenlik duvarı: telefonun Wi-Fi ile bağlanabilmesi için
Filename: "netsh.exe"; Parameters: "advfirewall firewall delete rule name=""TactPad"""; Flags: runhidden waituntilterminated
Filename: "netsh.exe"; Parameters: "advfirewall firewall add rule name=""TactPad"" dir=in action=allow program=""{app}\TactPad.exe"" enable=yes profile=any"; Flags: runhidden waituntilterminated
; Kurulum bitince uygulamayı aç (sessiz güncellemede de açılır)
Filename: "{app}\TactPad.exe"; Description: "TactPad - PC Remote'u başlat"; Flags: nowait postinstall runasoriginaluser

[UninstallRun]
Filename: "taskkill.exe"; Parameters: "/F /IM TactPad.exe"; Flags: runhidden; RunOnceId: "KillTactPad"
Filename: "netsh.exe"; Parameters: "advfirewall firewall delete rule name=""TactPad"""; Flags: runhidden; RunOnceId: "DelFw"

[Code]
function ServiceExists(Name: String): Boolean;
var Code: Integer;
begin
  Result := Exec(ExpandConstant('{sys}\sc.exe'), 'query ' + Name, '', SW_HIDE, ewWaitUntilTerminated, Code) and (Code = 0);
end;

function NeedViGEm(): Boolean;
begin
  Result := not ServiceExists('ViGEmBus');
end;

function NeedVJoy(): Boolean;
begin
  Result := not FileExists(ExpandConstant('{commonpf64}\vJoy\x64\vJoyInterface.dll'));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM TactPad.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := '';
end;
