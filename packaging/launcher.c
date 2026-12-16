// Start the bundled Python runtime with the application in the same directory.
#define UNICODE
#include <windows.h>
#include <wchar.h>
int WINAPI wWinMain(HINSTANCE app, HINSTANCE prev, LPWSTR args, int mode) {
    wchar_t root[32768], exe[32768];
    DWORD count = GetModuleFileNameW(NULL, root, 32768);
    if (count && count < 32700 && wcsrchr(root, L'\\')) {
        *wcsrchr(root, L'\\') = 0;
        wcscpy(exe, root);
        wcscat(exe, L"\\runtime\\pythonw.exe");
        wchar_t cmd[] = L"pythonw.exe -B runtime\\start.py";
        STARTUPINFOW si = {0};
        PROCESS_INFORMATION pi = {0};
        si.cb = sizeof(si);
        if (CreateProcessW(exe, cmd, NULL, NULL, FALSE, 0, NULL, root, &si, &pi)) {
            CloseHandle(pi.hThread);
            CloseHandle(pi.hProcess);
            return 0;
        }
    }
    MessageBoxW(NULL,L"Extract the full ZIP, including the runtime folder.",L"DriftChat",MB_ICONERROR);
    return 1;
}
