#include <CoreFoundation/CoreFoundation.h>
#include <CoreMedia/CoreMedia.h>
#include <VideoToolbox/VideoToolbox.h>
#include <stdio.h>

static void callback(void *context, void *frame_context, OSStatus status,
                     VTEncodeInfoFlags flags, CMSampleBufferRef sample) {
    (void)context;
    (void)frame_context;
    (void)status;
    (void)flags;
    (void)sample;
}

static void string_value(CFStringRef source, char *out, size_t capacity) {
    if (!source || !CFStringGetCString(source, out, capacity,
                                      kCFStringEncodingUTF8)) {
        snprintf(out, capacity, "<missing>");
    }
}

static void try_encoder(CFStringRef identifier, CMVideoCodecType codec,
                        Boolean require_hardware, const char *label) {
    CFMutableDictionaryRef specification = CFDictionaryCreateMutable(
        kCFAllocatorDefault, 0, &kCFTypeDictionaryKeyCallBacks,
        &kCFTypeDictionaryValueCallBacks);
    CFDictionarySetValue(specification,
                         kVTVideoEncoderSpecification_EncoderID, identifier);
    if (require_hardware) {
        CFDictionarySetValue(specification,
            kVTVideoEncoderSpecification_RequireHardwareAcceleratedVideoEncoder,
            kCFBooleanTrue);
    }
    VTCompressionSessionRef session = NULL;
    OSStatus status = VTCompressionSessionCreate(
        kCFAllocatorDefault, 1280, 720, codec, specification, NULL, NULL,
        callback, NULL, &session);
    printf("  %s session status: %d\n", label, (int)status);
    if (session) {
        CFTypeRef hardware = NULL;
        OSStatus property = VTSessionCopyProperty(
            session, kVTCompressionPropertyKey_UsingHardwareAcceleratedVideoEncoder,
            kCFAllocatorDefault, &hardware);
        printf("  selected hardware: %s (property status %d)\n",
               property == noErr
                   ? (hardware == kCFBooleanTrue ? "yes" : "no") : "unknown",
               (int)property);
        if (hardware) CFRelease(hardware);
        VTCompressionSessionInvalidate(session);
        CFRelease(session);
    }
    CFRelease(specification);
}

int main(void) {
    CFArrayRef encoders = NULL;
    OSStatus status = VTCopyVideoEncoderList(NULL, &encoders);
    printf("Encoder list status: %d; entries: %ld\n", (int)status,
           encoders ? CFArrayGetCount(encoders) : 0L);
    if (status != noErr || !encoders) return 1;

    for (CFIndex i = 0; i < CFArrayGetCount(encoders); ++i) {
        CFDictionaryRef entry = CFArrayGetValueAtIndex(encoders, i);
        if (CFDictionaryGetValue(entry,
            kVTVideoEncoderList_IsHardwareAccelerated) != kCFBooleanTrue) {
            continue;
        }
        CFStringRef identifier = CFDictionaryGetValue(
            entry, kVTVideoEncoderList_EncoderID);
        CFStringRef name = CFDictionaryGetValue(
            entry, kVTVideoEncoderList_EncoderName);
        CFNumberRef codec_number = CFDictionaryGetValue(
            entry, kVTVideoEncoderList_CodecType);
        if (!identifier || !codec_number) continue;
        int32_t codec_value = 0;
        if (!CFNumberGetValue(codec_number, kCFNumberSInt32Type,
                              &codec_value)) continue;
        CMVideoCodecType codec = (CMVideoCodecType)codec_value;
        if (codec != kCMVideoCodecType_H264 &&
            codec != kCMVideoCodecType_HEVC) continue;
        char id_text[256], name_text[256];
        string_value(identifier, id_text, sizeof(id_text));
        string_value(name, name_text, sizeof(name_text));
        printf("%s candidate %ld: %s | %s\n",
               codec == kCMVideoCodecType_H264 ? "H.264" : "HEVC",
               (long)i, name_text, id_text);
        try_encoder(identifier, codec, true, "explicit ID + require hardware");
        try_encoder(identifier, codec, false, "explicit ID alone");
    }
    CFRelease(encoders);
    return 0;
}
