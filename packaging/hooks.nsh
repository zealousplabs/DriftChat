; Keep the user's startup preference during a silent update.
!macro NSIS_HOOK_PREUNINSTALL
  ClearErrors
  ${GetOptions} $CMDLINE "/UPDATE" $0
  ${If} ${Errors}
    ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "DriftChat"
    ${If} $0 == '"$INSTDIR\driftchat.exe" --minimized'
      DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "DriftChat"
    ${EndIf}
  ${EndIf}
  ClearErrors
!macroend
