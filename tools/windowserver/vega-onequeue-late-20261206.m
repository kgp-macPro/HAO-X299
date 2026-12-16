// Private Radeon VII WindowServer timing candidate. Never install without a bound snapshot.
// The previous constructor called MTLCopyAllDevices before Metal was available in WindowServer.
#import <Foundation/Foundation.h>
#import <objc/runtime.h>
#import <os/log.h>
#import <pthread.h>
#import <stdlib.h>
#import <string.h>
#import <time.h>
#import <unistd.h>

static id (*original_plain)(id, SEL);
static id (*original_count)(id, SEL, NSUInteger);
static id (*original_descriptor)(id, SEL, id);
static char queue_key;
static __thread int creating;
static volatile int first_queue_logged;

static id shared_queue(id device, id (^make)(void)) {
    id queue;
    @synchronized (device) {
        queue = objc_getAssociatedObject(device, &queue_key);
        if (!queue) {
            creating++;
            queue = make();
            creating--;
            if (queue) {
                objc_setAssociatedObject(device, &queue_key, queue, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
                [queue release];
            }
        }
    }
    if (__sync_bool_compare_and_swap(&first_queue_logged, 0, 1))
        os_log_error(OS_LOG_DEFAULT, "hao-onequeue-late: first hooked queue request queue=%{public}p", queue);
    return [queue retain];
}

static id one_plain(id device, SEL selector) {
    if (creating) return original_plain(device, selector);
    return shared_queue(device, ^{ return original_plain(device, selector); });
}

static id one_count(id device, SEL selector, NSUInteger count) {
    if (creating) return original_count(device, selector, count);
    return shared_queue(device, ^{ return original_count(device, selector, count); });
}

static id one_descriptor(id device, SEL selector, id descriptor) {
    if (creating) return original_descriptor(device, selector, descriptor);
    return shared_queue(device, ^{ return original_descriptor(device, selector, descriptor); });
}

static Method own_method(Class cls, SEL selector) {
    unsigned n = 0;
    Method *methods = class_copyMethodList(cls, &n);
    Method found = NULL;
    for (unsigned i = 0; i < n; ++i) {
        if (method_getName(methods[i]) == selector) { found = methods[i]; break; }
    }
    free(methods);
    return found;
}

static BOOL replace_for_exact_class(Class cls, SEL selector, IMP replacement) {
    Method method = class_getInstanceMethod(cls, selector);
    if (!method) return NO;
    Method own = own_method(cls, selector);
    if (own) { method_setImplementation(own, replacement); return YES; }
    return class_addMethod(cls, selector, replacement, method_getTypeEncoding(method));
}

static void *install_when_ready(void *unused) {
    (void)unused;
    @autoreleasepool {
        SEL plain = @selector(newCommandQueue);
        SEL count = @selector(newCommandQueueWithMaxCommandBufferCount:);
        SEL descriptor = NSSelectorFromString(@"newCommandQueueWithDescriptor:");
        for (unsigned attempt = 0; attempt < 4000; ++attempt) {
            Class cls = objc_lookUpClass("GFX9_MtlDevice");
            if (cls) {
                Method pm = class_getInstanceMethod(cls, plain);
                Method cm = class_getInstanceMethod(cls, count);
                Method dm = class_getInstanceMethod(cls, descriptor);
                if (pm && cm && dm) {
                    original_plain = (void *)method_getImplementation(pm);
                    original_count = (void *)method_getImplementation(cm);
                    original_descriptor = (void *)method_getImplementation(dm);
                    if (replace_for_exact_class(cls, plain, (IMP)one_plain)
                        && replace_for_exact_class(cls, count, (IMP)one_count)
                        && replace_for_exact_class(cls, descriptor, (IMP)one_descriptor)) {
                        os_log_error(OS_LOG_DEFAULT,
                                     "hao-onequeue-late: installed on %{public}s after %u ms",
                                     class_getName(cls), attempt * 15);
                    } else {
                        os_log_error(OS_LOG_DEFAULT,
                                     "hao-onequeue-late: incomplete selector installation");
                    }
                    return NULL;
                }
            }
            usleep(15000);
        }
        os_log_error(OS_LOG_DEFAULT, "hao-onequeue-late: timed out waiting for GFX9_MtlDevice selectors");
    }
    return NULL;
}

__attribute__((constructor)) static void schedule_onequeue(void) {
    const char *process = getprogname();
    if (!process || (strcmp(process, "WindowServer") && !getenv("HAO_QUEUE_ORACLE"))) return;
    if (getenv("HAO_ONEQUEUE_OFF")) return;
    os_log_error(OS_LOG_DEFAULT, "hao-onequeue-late: entered process=%{public}s", process);
    pthread_t worker;
    int status = pthread_create(&worker, NULL, install_when_ready, NULL);
    if (status) {
        os_log_error(OS_LOG_DEFAULT, "hao-onequeue-late: worker start failed status=%d", status);
        return;
    }
    pthread_detach(worker);
}
