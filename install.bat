@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul 2>&1

:: ============================================================
::   INSTALLER KOMPILER MINI BAHASA JAWA v1.0.0
::   Untuk Windows 11
:: ============================================================

title Installer Kompiler Bahasa Jawa

echo.
echo  ╔══════════════════════════════════════════════════════════╗
echo  ║        INSTALLER KOMPILER MINI BAHASA JAWA v1.0.0       ║
echo  ║        Kanggo Windows 11                                 ║
echo  ╚══════════════════════════════════════════════════════════╝
echo.

:: ─── CEK ADMIN ───────────────────────────────────────────────
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo  [!] Installer iki butuh hak Administrator.
    echo  [!] Klik kanan file iki, pilih "Run as administrator".
    echo.
    pause
    exit /b 1
)

echo  [✓] Hak Administrator terdeteksi
echo.

:: ─── CEK PYTHON ──────────────────────────────────────────────
echo  [*] Ngecek Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo  [✗] Python ora ditemokno ing sistem iki!
    echo.
    echo  Cara install Python:
    echo    1. Bukak browser, menyang https://www.python.org/downloads/
    echo    2. Download Python 3.10 utawa luwih anyar
    echo    3. Jalanno installer, centang "Add Python to PATH"
    echo    4. Jalanno installer iki maneh sawise Python keinstall
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo  [✓] %PYTHON_VER% ditemokno
echo.

:: ─── TENTUKAN FOLDER INSTALASI ───────────────────────────────
set INSTALL_DIR=%ProgramFiles%\KompilerJawa
echo  [*] Folder instalasi: %INSTALL_DIR%
echo.

:: ─── KONFIRMASI ──────────────────────────────────────────────
echo  Kompiler Bahasa Jawa bakal diinstall karo:
echo    - Folder  : %INSTALL_DIR%
echo    - Perintah: jawac (bisa dipakai saka mana wae)
echo    - Shortcut: Desktop lan Start Menu
echo.
set /p KONFIRMASI="  Terusno instalasi? (Y/N): "
if /i "!KONFIRMASI!" neq "Y" (
    echo.
    echo  Instalasi dibatalkan.
    pause
    exit /b 0
)
echo.

:: ─── BUAT FOLDER INSTALASI ───────────────────────────────────
echo  [*] Nggawe folder instalasi...
if exist "%INSTALL_DIR%" (
    echo  [*] Folder wis ana, ngapus file lawas...
    rmdir /s /q "%INSTALL_DIR%"
)
mkdir "%INSTALL_DIR%"
if %errorLevel% neq 0 (
    echo  [✗] Gagal nggawe folder: %INSTALL_DIR%
    pause
    exit /b 1
)
echo  [✓] Folder instalasi digawe

:: ─── SALIN FILE KOMPILER ─────────────────────────────────────
echo  [*] Nyalin file kompiler...

set SOURCE_DIR=%~dp0kompiler_jawa

:: Cek yen folder kompiler_jawa ana
if not exist "%SOURCE_DIR%" (
    :: Coba cari di folder yang sama dengan installer
    set SOURCE_DIR=%~dp0
)

set FILES=lexer.py parser.py ast_nodes.py semantic.py optimizer.py code_generator.py compiler.py contoh.jawa DOKUMENTASI.md

for %%f in (%FILES%) do (
    if exist "%SOURCE_DIR%%%f" (
        copy /y "%SOURCE_DIR%%%f" "%INSTALL_DIR%\" >nul
        echo  [✓] Nyalin %%f
    ) else (
        echo  [!] File %%f ora ditemokno, dilewati
    )
)

:: ─── BUAT LAUNCHER jawac.bat ─────────────────────────────────
echo  [*] Nggawe launcher jawac...
(
    echo @echo off
    echo :: Launcher Kompiler Bahasa Jawa
    echo if "%%~1"=="" ^(
    echo     python "%INSTALL_DIR%\compiler.py"
    echo ^) else ^(
    echo     python "%INSTALL_DIR%\compiler.py" %%*
    echo ^)
) > "%INSTALL_DIR%\jawac.bat"
echo  [✓] Launcher jawac.bat digawe

:: ─── BUAT LAUNCHER jawac.cmd (cadangan) ──────────────────────
(
    echo @echo off
    echo python "%INSTALL_DIR%\compiler.py" %%*
) > "%INSTALL_DIR%\jawac.cmd"

:: ─── DAFTARKAN KE PATH SYSTEM ────────────────────────────────
echo  [*] Nambahno jawac menyang PATH sistem...

:: Baca PATH saiki
for /f "tokens=2*" %%a in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^>nul') do set SYS_PATH=%%b

:: Cek yen wis ana
echo !SYS_PATH! | find /i "%INSTALL_DIR%" >nul
if %errorLevel% equ 0 (
    echo  [✓] Folder wis ana ing PATH
) else (
    :: Tambahno menyang PATH
    setx /M PATH "%INSTALL_DIR%;!SYS_PATH!" >nul 2>&1
    if %errorLevel% equ 0 (
        echo  [✓] Folder ditambahno menyang PATH sistem
    ) else (
        echo  [!] Gagal nambah PATH otomatis, coba manual
    )
)

:: ─── DAFTARKAN EKSTENSI .jawa ────────────────────────────────
echo  [*] Ndaftarno ekstensi .jawa...

reg add "HKCR\.jawa" /ve /t REG_SZ /d "BahasaJawaFile" /f >nul 2>&1
reg add "HKCR\BahasaJawaFile" /ve /t REG_SZ /d "File Program Bahasa Jawa" /f >nul 2>&1
reg add "HKCR\BahasaJawaFile\DefaultIcon" /ve /t REG_SZ /d "%SystemRoot%\System32\imageres.dll,-69" /f >nul 2>&1
reg add "HKCR\BahasaJawaFile\shell\open\command" /ve /t REG_SZ /d "cmd.exe /k python \"%INSTALL_DIR%\compiler.py\" \"%%1\"" /f >nul 2>&1
reg add "HKCR\BahasaJawaFile\shell\Compile\command" /ve /t REG_SZ /d "cmd.exe /k python \"%INSTALL_DIR%\compiler.py\" \"%%1\"" /f >nul 2>&1

echo  [✓] Ekstensi .jawa didaftarno (double-click file .jawa langsung dicompile)

:: ─── BUAT SHORTCUT DESKTOP ───────────────────────────────────
echo  [*] Nggawe shortcut Desktop...

set SHORTCUT_DESKTOP=%PUBLIC%\Desktop\Kompiler Bahasa Jawa.lnk
set VBS_TEMP=%TEMP%\make_shortcut.vbs

(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%SHORTCUT_DESKTOP%"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "cmd.exe"
    echo oLink.Arguments = "/k python ""%INSTALL_DIR%\compiler.py"""
    echo oLink.WorkingDirectory = "%INSTALL_DIR%"
    echo oLink.Description = "Kompiler Mini Bahasa Jawa"
    echo oLink.IconLocation = "%SystemRoot%\System32\imageres.dll, 69"
    echo oLink.Save
) > "%VBS_TEMP%"

cscript //nologo "%VBS_TEMP%" >nul 2>&1
del "%VBS_TEMP%" >nul 2>&1

if exist "%SHORTCUT_DESKTOP%" (
    echo  [✓] Shortcut Desktop digawe
) else (
    echo  [!] Shortcut Desktop gagal digawe
)

:: ─── BUAT SHORTCUT START MENU ────────────────────────────────
echo  [*] Nggawe shortcut Start Menu...

set START_MENU=%ProgramData%\Microsoft\Windows\Start Menu\Programs\Kompiler Bahasa Jawa
mkdir "%START_MENU%" >nul 2>&1

set SHORTCUT_START=%START_MENU%\Kompiler Bahasa Jawa.lnk
set VBS_TEMP2=%TEMP%\make_shortcut2.vbs

(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%SHORTCUT_START%"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "cmd.exe"
    echo oLink.Arguments = "/k python ""%INSTALL_DIR%\compiler.py"""
    echo oLink.WorkingDirectory = "%INSTALL_DIR%"
    echo oLink.Description = "Kompiler Mini Bahasa Jawa"
    echo oLink.IconLocation = "%SystemRoot%\System32\imageres.dll, 69"
    echo oLink.Save
) > "%VBS_TEMP2%"

cscript //nologo "%VBS_TEMP2%" >nul 2>&1
del "%VBS_TEMP2%" >nul 2>&1

:: Shortcut uninstaller di Start Menu
set SHORTCUT_UNINST=%START_MENU%\Uninstall Kompiler Bahasa Jawa.lnk
set VBS_TEMP3=%TEMP%\make_shortcut3.vbs
(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%SHORTCUT_UNINST%"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "cmd.exe"
    echo oLink.Arguments = "/k ""%INSTALL_DIR%\uninstall.bat"""
    echo oLink.WorkingDirectory = "%INSTALL_DIR%"
    echo oLink.Description = "Uninstall Kompiler Bahasa Jawa"
    echo oLink.Save
) > "%VBS_TEMP3%"
cscript //nologo "%VBS_TEMP3%" >nul 2>&1
del "%VBS_TEMP3%" >nul 2>&1

echo  [✓] Shortcut Start Menu digawe

:: ─── DAFTARKAN KE REGISTRY (Programs & Features) ─────────────
echo  [*] Ndaftarno ing Programs ^& Features...

set REG_UNINST=HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\KompilerBahasaJawa
reg add "%REG_UNINST%" /v "DisplayName" /t REG_SZ /d "Kompiler Mini Bahasa Jawa" /f >nul
reg add "%REG_UNINST%" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul
reg add "%REG_UNINST%" /v "Publisher" /t REG_SZ /d "Kompiler Jawa Project" /f >nul
reg add "%REG_UNINST%" /v "InstallLocation" /t REG_SZ /d "%INSTALL_DIR%" /f >nul
reg add "%REG_UNINST%" /v "UninstallString" /t REG_SZ /d "\"%INSTALL_DIR%\uninstall.bat\"" /f >nul
reg add "%REG_UNINST%" /v "NoModify" /t REG_DWORD /d 1 /f >nul
reg add "%REG_UNINST%" /v "NoRepair" /t REG_DWORD /d 1 /f >nul
echo  [✓] Didaftarno ing Programs ^& Features

:: ─── BUAT UNINSTALLER ────────────────────────────────────────
echo  [*] Nggawe uninstaller...
(
    echo @echo off
    echo chcp 65001 ^>nul 2^>^&1
    echo title Uninstall Kompiler Bahasa Jawa
    echo echo.
    echo echo  Uninstall Kompiler Mini Bahasa Jawa
    echo echo  =====================================
    echo echo.
    echo net session ^>nul 2^>^&1
    echo if %%errorLevel%% neq 0 ^(
    echo     echo  [!] Butuh hak Administrator. Klik kanan, Run as administrator.
    echo     pause
    echo     exit /b 1
    echo ^)
    echo set /p KONFIRMASI="  Beneran arep uninstall? (Y/N): "
    echo if /i "%%KONFIRMASI%%" neq "Y" ^( pause ^& exit /b 0 ^)
    echo echo.
    echo echo  [*] Ngapus file kompiler...
    echo rmdir /s /q "%INSTALL_DIR%" ^>nul 2^>^&1
    echo echo  [*] Ngapus ekstensi .jawa...
    echo reg delete "HKCR\.jawa" /f ^>nul 2^>^&1
    echo reg delete "HKCR\BahasaJawaFile" /f ^>nul 2^>^&1
    echo echo  [*] Ngapus saka Programs ^& Features...
    echo reg delete "%REG_UNINST%" /f ^>nul 2^>^&1
    echo echo  [*] Ngapus shortcut...
    echo del /f /q "%SHORTCUT_DESKTOP%" ^>nul 2^>^&1
    echo rmdir /s /q "%START_MENU%" ^>nul 2^>^&1
    echo echo  [*] Ngapus saka PATH...
    echo for /f "tokens=2*" %%%%a in ^('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^^^>nul'^) do set OLD_PATH=%%%%b
    echo set NEW_PATH=%%OLD_PATH:%INSTALL_DIR%;=%%
    echo setx /M PATH "%%NEW_PATH%%" ^>nul 2^>^&1
    echo echo.
    echo echo  [✓] Kompiler Bahasa Jawa wis diuninstall.
    echo echo  [✓] Maturnuwun wis nggunakno Kompiler Bahasa Jawa!
    echo echo.
    echo pause
) > "%INSTALL_DIR%\uninstall.bat"
echo  [✓] Uninstaller digawe

:: ─── SELESAI ─────────────────────────────────────────────────
echo.
echo  ============================================================
echo  [✓] INSTALASI SUKSES!
echo  ============================================================
echo.
echo  Cara nggunakno:
echo    1. Bukak Command Prompt / PowerShell anyar
echo    2. Ketik: jawac             (mode interaktif)
echo    3. Ketik: jawac program.jawa (jalanno file)
echo    4. Utawa double-click file .jawa langsung
echo.
echo  Folder instalasi : %INSTALL_DIR%
echo  Shortcut Desktop : Kompiler Bahasa Jawa
echo  Shortcut Start   : Start Menu ^> Kompiler Bahasa Jawa
echo.
echo  Maturnuwun wis nginstall Kompiler Bahasa Jawa!
echo.

set /p BUKA="  Arep nyoba jawac saiki? (Y/N): "
if /i "!BUKA!"=="Y" (
    start cmd /k "python "%INSTALL_DIR%\compiler.py""
)

pause
endlocal
