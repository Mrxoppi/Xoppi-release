' ============================================
'  JAVIS OS - open like an app (what the Desktop and Start menu shortcuts run)
'
'  Javis already running: only opens the window. Not running: starts it hidden through
'  start-javis.vbs /open, which waits for the server and then opens the window.
'
'  Why not point the shortcut straight at start-javis.vbs: that script ALWAYS stops the old
'  instance first, so clicking the icon a second time would restart the server and kill every
'  job running in the background. Same rule as "JAVIS OS.bat", minus the black console window.
'
'  ASCII only: wscript reads this file with the ANSI codepage.
' ============================================
Option Explicit
Dim fso, sh, root, port, url
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
root = fso.GetParentFolderName(WScript.ScriptFullName)

port = ReadPort()
url = "http://127.0.0.1:" & port

If ServerUp() Then
  OpenWindow
Else
  sh.Run "wscript.exe //nologo """ & root & "\start-javis.vbs"" /open", 0, False
End If

Function ServerUp()
  Dim http
  ServerUp = False
  On Error Resume Next
  Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
  http.setTimeouts 2000, 2000, 2000, 2000
  http.Open "GET", url & "/health", False
  http.Send
  If Err.Number = 0 Then
    If http.Status = 200 Then ServerUp = True
  End If
  Err.Clear
  On Error GoTo 0
End Function

Sub OpenWindow()
  ' App window (no address bar, own taskbar entry): Edge ships with every Windows 10/11,
  ' then Chrome, then whatever the default browser is.
  Dim cands, c
  cands = Array(sh.ExpandEnvironmentStrings("%ProgramFiles(x86)%") & "\Microsoft\Edge\Application\msedge.exe", _
                sh.ExpandEnvironmentStrings("%ProgramFiles%") & "\Microsoft\Edge\Application\msedge.exe", _
                sh.ExpandEnvironmentStrings("%ProgramFiles%") & "\Google\Chrome\Application\chrome.exe", _
                sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Google\Chrome\Application\chrome.exe")
  For Each c In cands
    If fso.FileExists(c) Then
      sh.Run """" & c & """ --app=" & url, 1, False
      Exit Sub
    End If
  Next
  sh.Run url, 1, False
End Sub

' JAVIS_PORT: the environment first, then .env (install.ps1 writes it there when 7790 is taken), then 7790.
Function ReadPort()
  Dim v, f, line
  v = sh.ExpandEnvironmentStrings("%JAVIS_PORT%")
  If v = "%JAVIS_PORT%" Then v = ""
  If v = "" And fso.FileExists(root & "\.env") Then
    On Error Resume Next
    Set f = fso.OpenTextFile(root & "\.env", 1)
    Do While Err.Number = 0 And Not f.AtEndOfStream
      line = Trim(f.ReadLine)
      If Left(line, 10) = "JAVIS_PORT" And InStr(line, "=") > 0 Then v = Trim(Replace(Replace(Mid(line, InStr(line, "=") + 1), """", ""), "'", ""))
    Loop
    f.Close
    Err.Clear
    On Error GoTo 0
  End If
  If Not IsNumeric(v) Then v = "7790"
  ReadPort = v
End Function
