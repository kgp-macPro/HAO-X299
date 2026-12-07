#include <stdlib.h>
#include <unistd.h>
#include <stdio.h>
int main(int argc, char **argv) {
    const char *exe = "/Applications/Xcode-27.2.app/Contents/MacOS/Xcode";
    if (setenv("DEVELOPER_DIR", "/Applications/Xcode-27.2.app/Contents/Developer", 1) != 0) return 70;
    if (setenv("XCBBUILDSERVICE_PATH", "/Applications/Xcode-27.2-Support/SWBBuildServiceBundle", 1) != 0) return 70;
    if (setenv("MallocNanoZone", "0", 1) != 0) return 70;
    if (setenv("DVT_PLUG_INS_TO_IGNORE", "com.apple.dt.IDEVisionSupportCore,com.apple.dt.IDEiOSPlatformSupportCore", 1) != 0) return 70;
    char **child = calloc((size_t)argc + 2, sizeof(char *));
    if (!child) return 70;
    child[0] = (char *)exe;
    for (int i = 1; i < argc; ++i) child[i] = argv[i];
    child[argc] = NULL;
    execv(exe, child);
    perror("Xcode 27.2 launch");
    return 127;
}
