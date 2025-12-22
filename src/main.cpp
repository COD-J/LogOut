#include <windows.h>
#include <string>
#include <vector>
#include <set>
#include <iostream>
#include <shellapi.h>
#include <tlhelp32.h>
#include <filesystem>

namespace fs = std::filesystem;

// ID for the button and timer
#define ID_LOGOUT_BUTTON 1
#define ID_MONITOR_TIMER 2

// Global variables
HWND hButton;
HWND hLabel;
std::set<std::wstring> detectedApps;

// List of apps we want to watch for
std::vector<std::wstring> watchList = {
    L"chrome.exe",
    L"msedge.exe",
    L"firefox.exe",
    L"discord.exe",
    L"steam.exe",
    L"spotify.exe"
};

// Function to check if a process is running
bool IsProcessRunning(const std::wstring& processName) {
    bool exists = false;
    PROCESSENTRY32 entry;
    entry.dwSize = sizeof(PROCESSENTRY32);

    HANDLE snapshot = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, NULL);

    if (Process32First(snapshot, &entry)) {
        while (Process32Next(snapshot, &entry)) {
            if (_wcsicmp(entry.szExeFile, processName.c_str()) == 0) {
                exists = true;
                break;
            }
        }
    }

    CloseHandle(snapshot);
    return exists;
}

// Function to kill a process by name
void KillProcessByName(const std::wstring& processName) {
    std::wstring command = L"taskkill /F /IM " + processName;
    _wsystem(command.c_str());
}

// Helper to get Environment Variable
std::wstring GetEnvVar(const std::wstring& varName) {
    wchar_t path[MAX_PATH];
    if (GetEnvironmentVariableW(varName.c_str(), path, MAX_PATH) > 0) {
        return std::wstring(path);
    }
    return L"";
}

// Function to clear browser cookies (The "Nuclear" Log Out)
void ClearBrowserCookies() {
    // 1. Chrome & Edge (Located in LocalAppData)
    std::wstring localAppData = GetEnvVar(L"LOCALAPPDATA");
    if (!localAppData.empty()) {
        std::vector<std::wstring> cookiePaths = {
            localAppData + L"\\Google\\Chrome\\User Data\\Default\\Network\\Cookies",
            localAppData + L"\\Google\\Chrome\\User Data\\Default\\Network\\Cookies-journal",
            localAppData + L"\\Microsoft\\Edge\\User Data\\Default\\Network\\Cookies",
            localAppData + L"\\Microsoft\\Edge\\User Data\\Default\\Network\\Cookies-journal"
        };

        for (const auto& path : cookiePaths) {
            DeleteFileW(path.c_str());
        }
    }

    // 2. Firefox (Located in AppData/Roaming with random profile names)
    std::wstring appData = GetEnvVar(L"APPDATA");
    if (!appData.empty()) {
        std::wstring firefoxProfiles = appData + L"\\Mozilla\\Firefox\\Profiles";
        
        // We must iterate because the folder name is random (e.g., "x8d9s7f.default")
        if (fs::exists(firefoxProfiles)) {
            try {
                for (const auto& entry : fs::directory_iterator(firefoxProfiles)) {
                    if (entry.is_directory()) {
                        // Construct path to cookies.sqlite
                        fs::path cookieFile = entry.path() / "cookies.sqlite";
                        fs::path cookieWal = entry.path() / "cookies.sqlite-wal"; // Write-Ahead Log
                        
                        // Attempt to delete
                        std::error_code ec;
                        fs::remove(cookieFile, ec);
                        fs::remove(cookieWal, ec);
                    }
                }
            } catch (...) {
                // Swallow errors to prevent crashing if a file is locked
            }
        }
    }
}

// Update the UI label with detected apps
void UpdateLabel(HWND hwnd) {
    std::wstring text = L"Monitoring Session...\nDetected Apps:\n";
    if (detectedApps.empty()) {
        text += L"(None yet)";
    } else {
        for (const auto& app : detectedApps) {
            text += app + L"\n";
        }
    }
    SetWindowText(hLabel, text.c_str());
}

// The "Log Out" Logic
void PerformLogOut() {
    if (detectedApps.empty()) {
        MessageBox(NULL, L"No apps detected to close.", L"Info", MB_OK);
        return;
    }

    std::wstring message = L"Closing the following apps:\n";
    for (const auto& app : detectedApps) {
        message += app + L"\n";
        KillProcessByName(app);
    }
    
    // Clear the list after closing
    detectedApps.clear();
    
    // 2. Wait a moment for file locks to release (Browsers take a moment to close)
    Sleep(2000);

    // 3. Clear Browser Data
    // This deletes the "Cookies" file, effectively logging you out of ALL websites.
    ClearBrowserCookies(); 

    MessageBox(NULL, message.c_str(), L"Session Ended & Cookies Cleared", MB_OK | MB_ICONINFORMATION);
}

// Window Procedure
LRESULT CALLBACK WindowProc(HWND hwnd, UINT uMsg, WPARAM wParam, LPARAM lParam) {
    switch (uMsg) {
    case WM_CREATE:
        // Create the Log Out button
        hButton = CreateWindow(
            L"BUTTON",  // Predefined class; Unicode assumed 
            L"LOG OUT ALL",      // Button text 
            WS_TABSTOP | WS_VISIBLE | WS_CHILD | BS_DEFPUSHBUTTON,  // Styles 
            50,         // x position 
            150,         // y position 
            200,        // Button width
            60,         // Button height
            hwnd,       // Parent window
            (HMENU)ID_LOGOUT_BUTTON,       // No menu.
            (HINSTANCE)GetWindowLongPtr(hwnd, GWLP_HINSTANCE), 
            NULL);      // Pointer not needed.

        // Create a label to show status
        hLabel = CreateWindow(
            L"STATIC",
            L"Monitoring Session...",
            WS_VISIBLE | WS_CHILD | SS_LEFT,
            50, 20, 300, 120,
            hwnd, NULL, (HINSTANCE)GetWindowLongPtr(hwnd, GWLP_HINSTANCE), NULL
        );

        // Start a timer to check for apps every 2 seconds
        SetTimer(hwnd, ID_MONITOR_TIMER, 2000, NULL);
        return 0;

    case WM_TIMER:
        if (wParam == ID_MONITOR_TIMER) {
            bool changed = false;
            for (const auto& app : watchList) {
                if (IsProcessRunning(app)) {
                    if (detectedApps.find(app) == detectedApps.end()) {
                        detectedApps.insert(app);
                        changed = true;
                    }
                }
            }
            if (changed) {
                UpdateLabel(hwnd);
            }
        }
        return 0;

    case WM_COMMAND:
        if (LOWORD(wParam) == ID_LOGOUT_BUTTON) {
            PerformLogOut();
            UpdateLabel(hwnd); // Update UI to show list is empty
        }
        return 0;

    case WM_DESTROY:
        KillTimer(hwnd, ID_MONITOR_TIMER);
        PostQuitMessage(0);
        return 0;

    case WM_PAINT:
        {
            PAINTSTRUCT ps;
            HDC hdc = BeginPaint(hwnd, &ps);
            FillRect(hdc, &ps.rcPaint, (HBRUSH) (COLOR_WINDOW+1));
            EndPaint(hwnd, &ps);
        }
        return 0;

    }
    return DefWindowProc(hwnd, uMsg, wParam, lParam);
}

// Entry Point
int WINAPI wWinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, PWSTR pCmdLine, int nCmdShow) {
    // Register the window class.
    const wchar_t CLASS_NAME[]  = L"AutoLogOutWindowClass";
    
    WNDCLASS wc = { };
    wc.lpfnWndProc = WindowProc;
    wc.hInstance = hInstance;
    wc.lpszClassName = CLASS_NAME;
    wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    wc.hCursor = LoadCursor(NULL, IDC_ARROW);

    RegisterClass(&wc);

    // Create the window.
    HWND hwnd = CreateWindowEx(
        0,                              // Optional window styles.
        CLASS_NAME,                     // Window class
        L"Auto Log Out Manager",        // Window text
        WS_OVERLAPPEDWINDOW,            // Window style
        CW_USEDEFAULT, CW_USEDEFAULT, 400, 250, // Size and position
        NULL,       // Parent window    
        NULL,       // Menu
        hInstance,  // Instance handle
        NULL        // Additional application data
    );

    if (hwnd == NULL) {
        return 0;
    }

    ShowWindow(hwnd, nCmdShow);

    // Run the message loop.
    MSG msg = { };
    while (GetMessage(&msg, NULL, 0, 0) > 0) {
        TranslateMessage(&msg);
        DispatchMessage(&msg);
    }

    return 0;
}
