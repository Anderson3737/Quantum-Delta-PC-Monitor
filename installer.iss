[Setup]
AppName=Quantum Delta PC Performance Monitor
AppVersion=1.0
AppPublisher=Quantum Delta Project
AppPublisherURL=https://github.com/Anderson3737/Quantum-Delta-PC-Monitor
AppSupportURL=https://github.com/Anderson3737/Quantum-Delta-PC-Monitor
AppUpdatesURL=https://github.com/Anderson3737/Quantum-Delta-PC-Monitor
DefaultDirName={commonpf64}\Quantum Delta PC Performance Monitor
DefaultGroupName=Quantum Delta PC Performance Monitor
OutputDir=installer_output
OutputBaseFilename=Quantum Delta PC Performance Monitor Setup
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=admin
WizardStyle=modern
UninstallDisplayName=Quantum Delta PC Performance Monitor
UninstallDisplayIcon={app}\icon.ico
SetupIconFile=assets\icon.ico
InfoAfterFile=after_install.txt

[Tasks]
Name: "startup"; Description: "Start automatically with Windows (recommended)"; GroupDescription: "Additional options:"; Flags: checkedonce

[Files]
Source: "dist\QuantumDelta.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "User Instructions.txt"; DestDir: "{app}"; DestName: "User Instructions.txt"; Flags: ignoreversion

[Icons]
Name: "{commondesktop}\Quantum Delta PC Performance Monitor"; Filename: "{app}\QuantumDelta.exe"; IconFilename: "{app}\icon.ico"

[Run]
Filename: "{sys}\schtasks.exe"; \
  Parameters: "/Create /F /RL HIGHEST /SC ONLOGON /TN ""Quantum Delta PC Performance Monitor"" /TR ""'{app}\QuantumDelta.exe'"""; \
  Flags: runhidden waituntilterminated; \
  Tasks: startup; \
  StatusMsg: "Configuring automatic startup..."

Filename: "{sys}\schtasks.exe"; \
  Parameters: "/Run /TN ""Quantum Delta PC Performance Monitor"""; \
  Flags: runhidden nowait postinstall skipifsilent; \
  Tasks: startup; \
  Description: "Launch Quantum Delta PC Performance Monitor now"

[UninstallRun]
Filename: "{sys}\schtasks.exe"; \
  Parameters: "/Delete /F /TN ""Quantum Delta PC Performance Monitor"""; \
  Flags: runhidden; \
  RunOnceId: "DeleteStartupTask"