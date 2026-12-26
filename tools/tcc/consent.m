// SPDX-License-Identifier: MIT
// Copyright (c) 2026 KGP.
// App-scoped public version; exact physically executed source is in reference/.
// Check mode never changes grants. Only the six named app/service pairs exist.
// API technique: Jeremy Legendre's tccplus (MIT), https://github.com/jslegendre/tccplus.
// Also reviewed: NullMoth RuntimeCheck/tcc_grant.m. No upstream binary is used.
#import <Foundation/Foundation.h>
#import <Security/Security.h>
#include <dlfcn.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/sysctl.h>
#include <string.h>

typedef Boolean (*SetBundleAccess)(CFStringRef, CFBundleRef, Boolean);

static void printJSON(NSDictionary *value) {
    NSData *data = [NSJSONSerialization dataWithJSONObject:value options:NSJSONWritingPrettyPrinted error:NULL];
    fwrite(data.bytes, 1, data.length, stdout);
    fputc('\n', stdout);
}

static BOOL hasManagerEntitlement(void) {
    SecCodeRef selfCode = NULL;
    CFDictionaryRef information = NULL;
    BOOL result = NO;
    if (SecCodeCopySelf(kSecCSDefaultFlags, &selfCode) == errSecSuccess &&
        SecCodeCopySigningInformation(selfCode, kSecCSSigningInformation, &information) == errSecSuccess) {
        NSDictionary *items = (__bridge NSDictionary *)information;
        NSDictionary *entitlements = items[(__bridge NSString *)kSecCodeInfoEntitlementsDict];
        result = [entitlements[@"com.apple.private.tcc.manager"] boolValue];
    }
    if (information) CFRelease(information);
    if (selfCode) CFRelease(selfCode);
    return result;
}

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        NSString *operation = argc >= 2 ? @(argv[1]) : @"";
        BOOL consent = argc == 3 && strcmp(argv[2], "--owner-consent") == 0;
        BOOL check = [operation isEqualToString:@"--check"];
        BOOL tune = [operation isEqualToString:@"--grant-logitune"];
        BOOL obs = [operation isEqualToString:@"--grant-obs"];
        BOOL ark = [operation isEqualToString:@"--grant-ark"];
        if ((!check && !tune && !obs && !ark) || (check && argc != 2)) {
            printJSON(@{@"ok": @NO, @"error": @"usage: app-device-consent --check|--grant-logitune|--grant-obs|--grant-ark"});
            return 2;
        }
        if (!check && !consent) {
            printJSON(@{@"ok": @NO, @"error": @"explicit --owner-consent is required for a grant", @"permissions_changed": @NO});
            return 2;
        }
        struct stat console;
        if (getuid() == 0 || geteuid() != getuid() || stat("/dev/console", &console) != 0 || getuid() != console.st_uid) {
            printJSON(@{@"ok": @NO, @"error": @"run as the logged-in desktop user, without sudo", @"permissions_changed": @NO});
            return 2;
        }
        char build[128] = {0};
        size_t buildLength = sizeof(build);
        if (sysctlbyname("kern.osversion", build, &buildLength, NULL, 0) != 0 || strcmp(build, "26B131") != 0) {
            printJSON(@{@"ok": @NO, @"error": @"this private-API recipe is limited to the tested 26B131 build", @"permissions_changed": @NO});
            return 2;
        }
        NSArray *targets = @[
            @{@"path": @"/Applications/Logi Tune.app", @"id": @"com.logitech.logitune",
              @"services": @[@"kTCCServiceCamera", @"kTCCServiceMicrophone"],
              @"usageKeys": @[@"NSCameraUsageDescription", @"NSMicrophoneUsageDescription"]},
            @{@"path": @"/Applications/OBS.app", @"id": @"com.obsproject.obs-studio",
              @"services": @[@"kTCCServiceCamera", @"kTCCServiceMicrophone"],
              @"usageKeys": @[@"NSCameraUsageDescription", @"NSMicrophoneUsageDescription"]},
            @{@"path": @"/Library/Audio/Plug-Ins/HAL/ARK.driver/Contents/Resources/Audio Routing Kit (ARK).app",
              @"id": @"com.rogueamoeba.arkaudiod",
              @"services": @[@"kTCCServiceMicrophone", @"kTCCServiceAudioCapture"],
              @"usageKeys": @[@"NSMicrophoneUsageDescription", @"NSAudioCaptureUsageDescription"]}
        ];
        void *framework = dlopen("/System/Library/PrivateFrameworks/TCC.framework/Versions/A/TCC", RTLD_LOCAL | RTLD_LAZY);
        SetBundleAccess setAccess = framework ? (SetBundleAccess)dlsym(framework, "TCCAccessSetForBundle") : NULL;
        NSMutableArray *plan = [NSMutableArray array];
        NSArray *validationTargets = check ? targets : @[targets[tune ? 0 : (obs ? 1 : 2)]];
        for (NSDictionary *target in validationTargets) {
            NSBundle *bundle = [NSBundle bundleWithPath:target[@"path"]];
            BOOL valid = [bundle.bundleIdentifier isEqualToString:target[@"id"]];
            for (NSString *key in target[@"usageKeys"]) {
                valid = valid && [bundle.infoDictionary[key] length] > 0;
            }
            if (!valid && !check) {
                printJSON(@{@"ok": @NO, @"error": @"app identity or required usage string differs", @"app": target[@"id"]});
                return 1;
            }
            [plan addObject:@{@"app": target[@"id"], @"path": target[@"path"], @"services": target[@"services"], @"available": @(valid)}];
        }
        if (check) {
            printJSON(@{@"ok": @(setAccess != NULL), @"operation": @"read-only capability check",
                        @"set_for_bundle_api_present": @(setAccess != NULL),
                        @"manager_entitlement_present": @(hasManagerEntitlement()), @"proposed_scope": plan,
                        @"permissions_changed": @NO, @"camera_or_microphone_capture_started": @NO});
            if (framework) dlclose(framework);
            return setAccess ? 0 : 1;
        }
        if (!setAccess || !hasManagerEntitlement()) {
            printJSON(@{@"ok": @NO, @"error": @"grant mode requires the reviewed API and explicitly approved manager-signed helper", @"permissions_changed": @NO});
            return 1;
        }
        NSDictionary *selected = targets[tune ? 0 : (obs ? 1 : 2)];
        NSURL *url = [NSURL fileURLWithPath:selected[@"path"] isDirectory:YES];
        CFBundleRef bundle = CFBundleCreate(kCFAllocatorDefault, (__bridge CFURLRef)url);
        if (!bundle) return 1;
        NSMutableArray *results = [NSMutableArray array];
        BOOL allPassed = YES;
        for (NSString *service in selected[@"services"]) {
            BOOL accepted = setAccess((__bridge CFStringRef)service, bundle, true);
            allPassed = allPassed && accepted;
            [results addObject:@{@"service": service, @"setter_accepted": @(accepted)}];
        }
        CFRelease(bundle);
        printJSON(@{@"ok": @(allPassed), @"operation": @"explicit app-specific grant",
                    @"app": selected[@"id"], @"results": results,
                    @"camera_or_microphone_capture_started": @NO,
                    @"note": @"API acceptance is not a hardware result; verify the UI and actual capture separately"});
        if (framework) dlclose(framework);
        return allPassed ? 0 : 1;
    }
}
