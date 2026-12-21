#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <dlfcn.h>
#import <mach-o/dyld.h>
#import <objc/runtime.h>
#import <os/log.h>
#include <limits.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#import "RenderBoxSpecialization.inc"

static const char *const targetPaths[] = {
    "/System/Library/CoreServices/iconservicesagent",
    "/System/Library/CoreServices/ControlCenter.app/Contents/MacOS/ControlCenter",
    "/System/Library/CoreServices/MenuBarAgent.app/Contents/MacOS/MenuBarAgent",
};

/* UI hosts observed on the physical X299. Keep widgets and dynamic icons. */
static const char *const generalUIPaths[] = {
    "/System/Library/Frameworks/Security.framework/Versions/A/MachServices/SecurityAgent.bundle/Contents/MacOS/SecurityAgent",
    "/Applications/About This Hack-glass.app/Contents/MacOS/About This Hack-glass",
    "/System/Library/CoreServices/Dock.app/Contents/MacOS/Dock",
    "/System/Library/CoreServices/Dock.app/Contents/XPCServices/DockHelper.xpc/Contents/MacOS/DockHelper",
    "/System/Library/CoreServices/Dock.app/Contents/XPCServices/com.apple.dock.extra.xpc/Contents/MacOS/com.apple.dock.extra",
    "/System/Library/CoreServices/NotificationCenter.app/Contents/MacOS/NotificationCenter",
    "/System/Library/CoreServices/SystemUIServer.app/Contents/MacOS/SystemUIServer",
    "/System/Library/CoreServices/WallpaperAgent.app/Contents/MacOS/WallpaperAgent",
    "/System/Library/CoreServices/loginwindow.app/Contents/MacOS/loginwindow",
    "/System/Library/PrivateFrameworks/ChronoCore.framework/Support/chronod",
    "/System/Library/Frameworks/AppKit.framework/Versions/C/XPCServices/ThemeWidgetControlViewService.xpc/Contents/MacOS/ThemeWidgetControlViewService",
};

/* Local A/B candidate only. These processes do not need the widget adapter. */
static const char *const excludedPaths[] = {
    "/System/Applications/Maps.app/Contents/MacOS/Maps",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Users/kgp/Applications/Brave Browser Apps.localized/YouTube.app/Contents/MacOS/app_mode_loader",
    "/Applications/extFS for Mac.app/Contents/Resources/FSMenuApp.app/Contents/MacOS/FSMenuApp",
    "/Applications/extFS for Mac.app/Contents/MacOS/FSApp",
};

/* A/B: keep the widget adapter, but do not activate it in Settings UI hosts. */
static BOOL isSettingsUIExtension(const char *executable) {
    static const char prefix[] = "/System/Library/ExtensionKit/Extensions/";
    if (strncmp(executable, prefix, sizeof(prefix) - 1)) return NO;
    @autoreleasepool {
        NSDictionary *attributes = [[NSBundle mainBundle]
            objectForInfoDictionaryKey:@"EXAppExtensionAttributes"];
        NSString *point = attributes[@"EXExtensionPointIdentifier"];
        return [point isEqualToString:@"com.apple.Settings.extension.ui"];
    }
}

static BOOL isWidgetExtension(const char *executable) {
    static const char prefix[] = "/System/Library/ExtensionKit/Extensions/";
    if (strncmp(executable, prefix, sizeof(prefix) - 1) &&
        !strstr(executable, ".appex/Contents/MacOS/")) return NO;
    @autoreleasepool {
        NSDictionary *info = [[NSBundle mainBundle] infoDictionary];
        NSDictionary *legacy = info[@"NSExtension"];
        NSDictionary *extensionKit = info[@"EXAppExtensionAttributes"];
        NSString *point = legacy[@"NSExtensionPointIdentifier"] ?:
            extensionKit[@"EXExtensionPointIdentifier"];
        return [point isEqualToString:@"com.apple.widgetkit-extension"];
    }
}

__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {
    static dispatch_once_t once;
    static BOOL installed;
    dispatch_once(&once, ^{
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (![device.name isEqualToString:@"AMD Radeon VII"]) return;
        rbLiveProfile = YES;
        RBEnableLiveFallback();
        installed = installRenderBoxSpecialization(device);
        os_log_with_type(OS_LOG_DEFAULT, installed ? OS_LOG_TYPE_DEFAULT : OS_LOG_TYPE_ERROR,
                         "HAO X299 status RenderBox installed=%{public}d device=%{public}@",
                         installed, device.name);
    });
    return installed;
}

__attribute__((visibility("default"))) NSUInteger HAOStatusDestinationReads(void) {
    return RBCompletedDestinationReads();
}

/* Preserve the entry points of the installed RenderBox helper. */
__attribute__((visibility("default"))) BOOL HAOInstallRenderBoxTest(void) {
    return HAOInstallStatusRenderBox();
}

__attribute__((visibility("default"))) NSUInteger HAOTestDestinationReads(void) {
    return HAOStatusDestinationReads();
}

static void *activateForGeneralHost(void *unused) {
    (void)unused;
    for (unsigned attempt = 0; attempt < 60; ++attempt) {
        @autoreleasepool {
            id<MTLDevice> device = MTLCreateSystemDefaultDevice();
            if ([device.name isEqualToString:@"AMD Radeon VII"]) {
                BOOL installed = HAOInstallStatusRenderBox();
                os_log_with_type(OS_LOG_DEFAULT,
                                 installed ? OS_LOG_TYPE_DEFAULT : OS_LOG_TYPE_ERROR,
                                 "HAO X299 global RenderBox activation=%{public}d process=%{public}s",
                                 installed, getprogname());
                return NULL;
            }
        }
        sleep(1);
    }
    os_log_error(OS_LOG_DEFAULT,
                 "HAO X299 global RenderBox: Radeon VII unavailable after 60s process=%{public}s",
                 getprogname());
    return NULL;
}

__attribute__((constructor)) static void activateForStatusHosts(void) {
    const char *name = getprogname();
    if (name && !strcmp(name, "WindowServer")) return;
    char executable[PATH_MAX], resolved[PATH_MAX];
    uint32_t capacity = sizeof(executable);
    if (_NSGetExecutablePath(executable, &capacity) || !realpath(executable, resolved)) return;
    if (!strcmp(resolved, "/System/Applications/System Settings.app/Contents/MacOS/System Settings") ||
        isSettingsUIExtension(resolved)) {
        os_log_with_type(OS_LOG_DEFAULT, OS_LOG_TYPE_DEFAULT,
                         "HAO X299 RenderBox Settings A/B skipped process=%{public}s", getprogname());
        return;
    }
    for (size_t i = 0; i < sizeof(excludedPaths)/sizeof(excludedPaths[0]); ++i) {
        if (!strcmp(resolved, excludedPaths[i])) {
            os_log_with_type(OS_LOG_DEFAULT, OS_LOG_TYPE_DEFAULT,
                             "HAO X299 global RenderBox skipped process=%{public}s", getprogname());
            return;
        }
    }
    for (size_t i = 0; i < sizeof(targetPaths)/sizeof(targetPaths[0]); ++i) {
        if (!strcmp(resolved, targetPaths[i])) {
            @autoreleasepool { HAOInstallStatusRenderBox(); }
            return;
        }
    }
    BOOL eligible = isWidgetExtension(resolved);
    for (size_t i = 0; i < sizeof(generalUIPaths)/sizeof(generalUIPaths[0]); ++i)
        if (!strcmp(resolved, generalUIPaths[i])) eligible = YES;
    if (!eligible) return;
    pthread_t worker;
    if (pthread_create(&worker, NULL, activateForGeneralHost, NULL) == 0)
        pthread_detach(worker);
}
