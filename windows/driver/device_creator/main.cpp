#include <windows.h>
#include <swdevice.h>
#include <iostream>
#include <string>

#pragma comment(lib, "Swdevice.lib")

namespace {
struct CreateState {
    HANDLE eventHandle = nullptr;
    HRESULT result = E_PENDING;
    std::wstring instanceId;
};

VOID CALLBACK OnDeviceCreated(HSWDEVICE, HRESULT result, PVOID context, PCWSTR deviceInstanceId) {
    auto* state = static_cast<CreateState*>(context);
    state->result = result;
    if (deviceInstanceId) state->instanceId = deviceInstanceId;
    SetEvent(state->eventHandle);
}

bool IsAdministrator() {
    HANDLE token = nullptr;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &token)) return false;
    TOKEN_ELEVATION info{};
    DWORD size = sizeof(info);
    const BOOL ok = GetTokenInformation(token, TokenElevation, &info, sizeof(info), &size);
    CloseHandle(token);
    return ok && info.TokenIsElevated;
}
}

int wmain() {
    std::wcout << L"Drawing Tablet virtual display device helper\n";
    if (!IsAdministrator()) {
        std::wcerr << L"Run this program as Administrator.\n";
        return 1;
    }

    CreateState state;
    state.eventHandle = CreateEventW(nullptr, TRUE, FALSE, nullptr);
    if (!state.eventHandle) {
        std::wcerr << L"CreateEvent failed: " << GetLastError() << L"\n";
        return 2;
    }

    // This ID must match the model entry in DrawingTabletDriver.inf.
    static constexpr wchar_t hardwareIds[] = L"DrawingTabletDriver\0";
    SW_DEVICE_CREATE_INFO info{};
    info.cbSize = sizeof(info);
    info.pszInstanceId = L"DrawingTabletVirtualMonitor";
    info.pszzHardwareIds = hardwareIds;
    info.pszDeviceDescription = L"Drawing Tablet Virtual Display";
    info.CapabilityFlags = SWDeviceCapabilitiesRemovable |
        SWDeviceCapabilitiesSilentInstall |
        SWDeviceCapabilitiesDriverRequired;

    HSWDEVICE device = nullptr;
    HRESULT hr = SwDeviceCreate(L"DrawingTablet", L"HTREE\\ROOT\\0", &info,
        0, nullptr, OnDeviceCreated, &state, &device);

    if (FAILED(hr)) {
        std::wcerr << L"SwDeviceCreate failed: 0x" << std::hex
                   << static_cast<unsigned long>(hr) << L"\n";
        CloseHandle(state.eventHandle);
        return 3;
    }

    std::wcout << L"Waiting for Plug and Play enumeration...\n";
    if (WaitForSingleObject(state.eventHandle, 15000) != WAIT_OBJECT_0) {
        std::wcerr << L"Timed out waiting for device enumeration.\n";
        SwDeviceClose(device);
        CloseHandle(state.eventHandle);
        return 4;
    }

    if (FAILED(state.result)) {
        std::wcerr << L"Device enumeration failed: 0x" << std::hex
                   << static_cast<unsigned long>(state.result) << L"\n";
        SwDeviceClose(device);
        CloseHandle(state.eventHandle);
        return 5;
    }

    std::wcout << L"Virtual display device created: " << state.instanceId << L"\n";
    std::wcout << L"Keep this window open while using the virtual monitor.\n";
    std::wcout << L"Press ENTER to remove the virtual display device.\n";
    std::wstring ignored;
    std::getline(std::wcin, ignored);

    SwDeviceClose(device);
    CloseHandle(state.eventHandle);
    std::wcout << L"Virtual display device removed.\n";
    return 0;
}
