// Local, process-scoped Golden Gate compatibility experiment for extFS 15.0.30.
// The private DiskManagement selector is absent on 26B131 Intel. Do not
// replace an implementation if Apple supplies it in a later build.
#include <dlfcn.h>
#include <limits.h>
#include <mach-o/dyld.h>
#include <objc/runtime.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *target =
    "/Applications/extFS for Mac.app/Contents/Resources/FSMenuApp.app/Contents/MacOS/FSMenuApp";
static const char *app_target =
    "/Applications/extFS for Mac.app/Contents/MacOS/FSApp";
static const char *test_target =
    "/Volumes/Tahoe-beta - Data/HAO-X299/build/physical-970-pro/fat-mount-20261208/paragon-ui-compat/FSMenuApp-Test.app/Contents/MacOS/FSMenuApp";

static int hao_check_uefi_windows_boot_support(id self, SEL selector,
                                                signed char *supported) {
    (void)self;
    (void)selector;
    if (supported != NULL) {
        *supported = 0;
    }
    // The caller treats zero plus a true out-value as supported. Report
    // unsupported instead of inventing a Windows boot capability.
    return 1;
}

__attribute__((constructor)) static void install_compat(void) {
    char executable[PATH_MAX];
    uint32_t length = sizeof(executable);
    if (_NSGetExecutablePath(executable, &length) != 0) {
        return;
    }
    char resolved[PATH_MAX];
    if (realpath(executable, resolved) == NULL ||
        (strcmp(resolved, target) != 0 && strcmp(resolved, app_target) != 0 &&
         strcmp(resolved, test_target) != 0)) {
        return;
    }
    void *framework = dlopen(
        "/System/Library/PrivateFrameworks/DiskManagement.framework/DiskManagement",
        RTLD_NOW | RTLD_LOCAL);
    if (framework == NULL) {
        fprintf(stderr, "HAO extFS UI: DiskManagement unavailable: %s\n", dlerror());
        return;
    }
    Class manager = objc_getClass("DMManager");
    SEL missing = sel_registerName("checkUEFIWindowsBootSupport:");
    if (manager == Nil || class_getInstanceMethod(manager, missing) != NULL) {
        return;
    }
    if (class_addMethod(manager, missing,
                        (IMP)hao_check_uefi_windows_boot_support,
                        "i@:^c")) {
        fprintf(stderr, "HAO extFS UI: missing DiskManagement selector guarded\n");
    }
}
