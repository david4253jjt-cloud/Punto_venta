!include "MUI2.nsh"

Name "Inventario Ventas"
OutFile "InventarioVentasInstaller.exe"
InstallDir "$PROGRAMFILES\InventarioVentas"
InstallDirRegKey HKCU "Software\InventarioVentas" ""
RequestExecutionLevel admin

!define MUI_ABORTWARNING

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_LANGUAGE "Spanish"

Section "Inventario Ventas" SecApp
  SetOutPath "$INSTDIR"
  File /r "build\InventarioVentas\*"
  
  CreateShortCut "$DESKTOP\Inventario Ventas.lnk" "$INSTDIR\InventarioVentas.exe"
  CreateShortCut "$SMPROGRAMS\Inventario Ventas.lnk" "$INSTDIR\InventarioVentas.exe"
  
  WriteRegStr HKCU "Software\InventarioVentas" "" $INSTDIR
  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\Uninstall.exe"
  Delete "$DESKTOP\Inventario Ventas.lnk"
  Delete "$SMPROGRAMS\Inventario Ventas.lnk"
  RMDir /r "$INSTDIR"
  DeleteRegKey HKCU "Software\InventarioVentas"
SectionEnd