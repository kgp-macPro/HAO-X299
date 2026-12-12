#include <CoreFoundation/CoreFoundation.h>
#include <dlfcn.h>
#include <objc/message.h>
#include <objc/runtime.h>
#include <stdio.h>
#include <string.h>

// Diagnostic for the host-side macOS 27 Continuity Camera preference.
// The private API and key were identified by quantumaks:
// https://github.com/quantumaks/macos-continuity-camera-fix
// This tool changes only this one preference, and only on explicit --enable or
// --restore-disabled. It does not patch the system, EFI, kexts, or dyld cache.

static int read_flag(Class cls, SEL getter, CFStringRef key, int *out) {
    id value = ((id (*)(id, SEL, id))objc_msgSend)((id)cls, getter, (id)key);
    if (!value) {
        puts("host flag: absent (no change made)");
        return 1;
    }
    if (CFGetTypeID((CFTypeRef)value) != CFBooleanGetTypeID()) {
        printf("host flag: unexpected type %lu (no change made)\n",
               (unsigned long)CFGetTypeID((CFTypeRef)value));
        return 1;
    }
    *out = CFBooleanGetValue((CFBooleanRef)value) ? 1 : 0;
    printf("host flag: %d\n", *out);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2 || (strcmp(argv[1], "--inspect") && strcmp(argv[1], "--enable") &&
                       strcmp(argv[1], "--restore-disabled"))) {
        fprintf(stderr, "usage: %s --inspect|--enable|--restore-disabled\n", argv[0]);
        return 2;
    }
    if (!dlopen("/System/Library/PrivateFrameworks/AVFCapture.framework/Versions/A/AVFCapture", RTLD_NOW)) {
        fprintf(stderr, "AVFCapture load failed: %s\n", dlerror());
        return 3;
    }
    Class cls = objc_getClass("AVCaptureProprietaryDefaultsSingleton");
    SEL getter = sel_registerName("objectForKey:");
    SEL setter = sel_registerName("setObject:forKey:");
    SEL domain_getter = sel_registerName("proprietaryDefaultsDomainForClient");
    if (!cls || !class_getClassMethod(cls, getter) || !class_getClassMethod(cls, setter) ||
        !class_getClassMethod(cls, domain_getter)) {
        fputs("AVCapture proprietary defaults API unavailable\n", stderr);
        return 4;
    }
    id domain = ((id (*)(id, SEL))objc_msgSend)((id)cls, domain_getter);
    if (domain && CFGetTypeID((CFTypeRef)domain) == CFStringGetTypeID()) {
        char domain_text[256];
        if (CFStringGetCString((CFStringRef)domain, domain_text, sizeof domain_text,
                             kCFStringEncodingUTF8))
            printf("client domain: %s\n", domain_text);
    }
    CFStringRef key = CFSTR("global/continuitycapture/enabled-on-mac");
    int before = -1;
    if (read_flag(cls, getter, key, &before)) return 5;
    if (!strcmp(argv[1], "--inspect")) return 0;

    const int desired = !strcmp(argv[1], "--enable") ? 1 : 0;
    if (before == desired) {
        puts("already at requested value; no change made");
        return 0;
    }
    ((void (*)(id, SEL, id, id))objc_msgSend)((id)cls, setter,
        (id)(desired ? kCFBooleanTrue : kCFBooleanFalse), (id)key);
    int after = -1;
    if (read_flag(cls, getter, key, &after) || after != desired) {
        fputs("write did not verify\n", stderr);
        return 6;
    }
    puts("write verified in this process");
    return 0;
}
