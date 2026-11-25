#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <dlfcn.h>
#import <mach-o/dyld.h>
#import <objc/runtime.h>
#import <os/log.h>
#import <stdatomic.h>
#import "RenderBoxSpecialization.inc"

static const char agentPath[]="/System/Library/CoreServices/iconservicesagent";

__attribute__((visibility("default"))) BOOL HAOInstallRenderBoxTest(void) {
    static dispatch_once_t once;
    static BOOL ready;
    dispatch_once(&once,^{
        id<MTLDevice> device=MTLCreateSystemDefaultDevice();
        if(![device.name isEqualToString:@"AMD Radeon VII"])return;
        rbLiveProfile=YES;
        RBEnableLiveFallback();
        ready=installRenderBoxSpecialization(device);
        os_log_with_type(OS_LOG_DEFAULT, ready?OS_LOG_TYPE_DEFAULT:OS_LOG_TYPE_ERROR,
                         "HAO RenderBox test profile installed=%{public}d device=%{public}@",ready,device.name);
    });
    return ready;
}

__attribute__((visibility("default"))) NSUInteger HAOTestDestinationReads(void) {
    return RBCompletedDestinationReads();
}

__attribute__((constructor)) static void loadAgentFix(void) {
    if(strcmp(getprogname(),"iconservicesagent"))return;
    char executable[4096], resolved[4096];
    uint32_t capacity=sizeof(executable);
    if(_NSGetExecutablePath(executable,&capacity) || !realpath(executable,resolved) || strcmp(resolved,agentPath))return;
    @autoreleasepool { HAOInstallRenderBoxTest(); }
}
