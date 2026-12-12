#include <CoreFoundation/CoreFoundation.h>
#include <CoreMedia/CoreMedia.h>
#include <VideoToolbox/VideoToolbox.h>
#include <stdio.h>

static void output_callback(void *context, void *frame_context, OSStatus status,
                            VTEncodeInfoFlags flags, CMSampleBufferRef sample) {
    (void)context;
    (void)frame_context;
    (void)status;
    (void)flags;
    (void)sample;
}

static void report_session(const char *name, VTCompressionSessionRef session) {
    CFTypeRef value = NULL;
    OSStatus status = VTSessionCopyProperty(
        session, kVTCompressionPropertyKey_UsingHardwareAcceleratedVideoEncoder,
        kCFAllocatorDefault, &value);
    const char *hardware = status == noErr
        ? (value == kCFBooleanTrue ? "yes" : "no") : "unknown";
    printf("%s hardware selection: %s (property status %d)\n",
           name, hardware, (int)status);
    if (value) CFRelease(value);

    value = NULL;
    status = VTSessionCopyProperty(session, kVTCompressionPropertyKey_EncoderID,
                                   kCFAllocatorDefault, &value);
    char identifier[256] = "unknown";
    if (status == noErr && value && CFGetTypeID(value) == CFStringGetTypeID()) {
        CFStringGetCString((CFStringRef)value, identifier, sizeof(identifier),
                           kCFStringEncodingUTF8);
    }
    printf("%s encoder ID: %s (property status %d)\n",
           name, identifier, (int)status);
    if (value) CFRelease(value);
}

static void probe(const char *name, CMVideoCodecType codec) {
    printf("%s hardware decode advertised: %s\n", name,
           VTIsHardwareDecodeSupported(codec) ? "yes" : "no");

    CFMutableDictionaryRef spec = CFDictionaryCreateMutable(
        kCFAllocatorDefault, 0, &kCFTypeDictionaryKeyCallBacks,
        &kCFTypeDictionaryValueCallBacks);
    CFDictionarySetValue(spec,
        kVTVideoEncoderSpecification_RequireHardwareAcceleratedVideoEncoder,
        kCFBooleanTrue);

    VTCompressionSessionRef session = NULL;
    OSStatus status = VTCompressionSessionCreate(
        kCFAllocatorDefault, 1920, 1080, codec, spec, NULL, NULL,
        output_callback, NULL, &session);
    printf("%s hardware-only encode session: %s (status %d)\n", name,
           status == noErr ? "created" : "unavailable", (int)status);
    if (session) {
        report_session(name, session);
        VTCompressionSessionInvalidate(session);
        CFRelease(session);
    }
    CFRelease(spec);

    session = NULL;
    status = VTCompressionSessionCreate(
        kCFAllocatorDefault, 1920, 1080, codec, NULL, NULL, NULL,
        output_callback, NULL, &session);
    printf("%s default encode session: %s (status %d)\n", name,
           status == noErr ? "created" : "unavailable", (int)status);
    if (session) {
        report_session(name, session);
        VTCompressionSessionInvalidate(session);
        CFRelease(session);
    }
}

int main(void) {
    probe("H.264", kCMVideoCodecType_H264);
    probe("HEVC", kCMVideoCodecType_HEVC);
    CFArrayRef encoders = NULL;
    OSStatus status = VTCopyVideoEncoderList(NULL, &encoders);
    printf("Registered VideoToolbox encoders: %ld (status %d)\n",
           encoders ? CFArrayGetCount(encoders) : 0L, (int)status);
    if (encoders) {
        for (CFIndex i = 0; i < CFArrayGetCount(encoders); ++i) {
            CFDictionaryRef item = CFArrayGetValueAtIndex(encoders, i);
            CFStringRef codec = CFDictionaryGetValue(item, kVTVideoEncoderList_CodecName);
            CFStringRef encoder = CFDictionaryGetValue(item, kVTVideoEncoderList_EncoderName);
            CFBooleanRef hardware = CFDictionaryGetValue(item, kVTVideoEncoderList_IsHardwareAccelerated);
            char codec_name[128] = "unknown", encoder_name[256] = "unknown";
            if (codec) CFStringGetCString(codec, codec_name, sizeof(codec_name), kCFStringEncodingUTF8);
            if (encoder) CFStringGetCString(encoder, encoder_name, sizeof(encoder_name), kCFStringEncodingUTF8);
            printf("  %s | %s | hardware=%s\n", codec_name, encoder_name,
                   hardware == kCFBooleanTrue ? "yes" : "no");
        }
        CFRelease(encoders);
    }
    return 0;
}
