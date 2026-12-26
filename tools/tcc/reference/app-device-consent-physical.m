// Local, narrowly scoped TCC compatibility test. Check mode never changes grants.
// API technique: Jeremy Legendre's tccplus (MIT), https://github.com/jslegendre/tccplus.
// Also reviewed: NullMoth RuntimeCheck/tcc_grant.m. No upstream binary is used.
#import <Foundation/Foundation.h>
#import <Security/Security.h>
#include <dlfcn.h>
#include <unistd.h>

typedef Boolean (*SetBundleAccess)(CFStringRef, CFBundleRef, Boolean);

static void printJSON(NSDictionary *value) {
    NSData *data = [NSJSONSerialization dataWithJSONObject:value options:NSJSONWritingPrettyPrinted error:nil];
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
        NSString *operation = argc == 2 ? @(argv[1]) : @"";
        BOOL check = [operation isEqualToString:@"--check"];
        BOOL tune = [operation isEqualToString:@"--grant-logitune"];
        BOOL obs = [operation isEqualToString:@"--grant-obs"];
        BOOL ark = [operation isEqualToString:@"--grant-ark"];
        if (!check && !tune && !obs && !ark) {
            printJSON(@{@"ok": @NO, @"error": @"usage: app-device-consent --check|--grant-logitune|--grant-obs|--grant-ark"});
            return 2;
        }
        if (getuid() != 501 || geteuid() != 501) {
            printJSON(@{@"ok": @NO, @"error": @"local test is restricted to the current desktop user 501; do not use sudo"});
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
        for (NSDictionary *target in targets) {
            NSBundle *bundle = [NSBundle bundleWithPath:target[@"path"]];
            BOOL valid = [bundle.bundleIdentifier isEqualToString:target[@"id"]];
            for (NSString *key in target[@"usageKeys"]) {
                valid = valid && [bundle.infoDictionary[key] length] > 0;
            }
            if (!valid) {
                printJSON(@{@"ok": @NO, @"error": @"app identity or required usage string differs", @"app": target[@"id"]});
                return 1;
            }
            [plan addObject:@{@"app": target[@"id"], @"path": target[@"path"], @"services": target[@"services"]}];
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
