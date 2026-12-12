#include <CoreFoundation/CoreFoundation.h>
#include <CoreMedia/CoreMedia.h>
#include <CoreVideo/CoreVideo.h>
#include <VideoToolbox/VideoToolbox.h>
#include <stdint.h>
#include <stdio.h>

typedef struct {
    unsigned frames;
    size_t bytes;
    OSStatus callback_status;
} EncodeResult;

static void encoded(void *context, void *frame_context, OSStatus status,
                    VTEncodeInfoFlags flags, CMSampleBufferRef sample) {
    (void)frame_context;
    (void)flags;
    EncodeResult *result = context;
    if (status != noErr) {
        result->callback_status = status;
        return;
    }
    if (sample && CMSampleBufferDataIsReady(sample)) {
        result->frames++;
        result->bytes += CMSampleBufferGetTotalSampleSize(sample);
    }
}

static void check(const char *name, CMVideoCodecType codec) {
    CFMutableDictionaryRef specification = CFDictionaryCreateMutable(
        kCFAllocatorDefault, 0, &kCFTypeDictionaryKeyCallBacks,
        &kCFTypeDictionaryValueCallBacks);
    CFDictionarySetValue(specification,
        kVTVideoEncoderSpecification_RequireHardwareAcceleratedVideoEncoder,
        kCFBooleanTrue);

    CFMutableDictionaryRef image_attributes = CFDictionaryCreateMutable(
        kCFAllocatorDefault, 0, &kCFTypeDictionaryKeyCallBacks,
        &kCFTypeDictionaryValueCallBacks);
    int32_t pixel_format = kCVPixelFormatType_32BGRA;
    CFNumberRef format = CFNumberCreate(kCFAllocatorDefault, kCFNumberSInt32Type,
                                        &pixel_format);
    CFDictionarySetValue(image_attributes, kCVPixelBufferPixelFormatTypeKey,
                         format);
    CFRelease(format);
    CFDictionaryRef empty = CFDictionaryCreate(
        kCFAllocatorDefault, NULL, NULL, 0, &kCFTypeDictionaryKeyCallBacks,
        &kCFTypeDictionaryValueCallBacks);
    CFDictionarySetValue(image_attributes, kCVPixelBufferIOSurfacePropertiesKey,
                         empty);
    CFRelease(empty);

    EncodeResult result = {0, 0, noErr};
    VTCompressionSessionRef session = NULL;
    OSStatus status = VTCompressionSessionCreate(
        kCFAllocatorDefault, 1280, 720, codec, specification,
        image_attributes, NULL,
        encoded, &result, &session);
    CFRelease(specification);
    printf("%s hardware session: %d\n", name, (int)status);
    if (status != noErr || !session) {
        CFRelease(image_attributes);
        return;
    }

    CFTypeRef hardware = NULL;
    OSStatus property_status = VTSessionCopyProperty(
        session, kVTCompressionPropertyKey_UsingHardwareAcceleratedVideoEncoder,
        kCFAllocatorDefault, &hardware);
    printf("%s hardware selected: %s (status %d)\n", name,
           property_status == noErr
               ? (hardware == kCFBooleanTrue ? "yes" : "no") : "unknown",
           (int)property_status);
    if (hardware) CFRelease(hardware);

    VTSessionSetProperty(session, kVTCompressionPropertyKey_RealTime,
                         kCFBooleanTrue);
    status = VTCompressionSessionPrepareToEncodeFrames(session);
    printf("%s prepare: %d\n", name, (int)status);
    CVPixelBufferPoolRef pool = VTCompressionSessionGetPixelBufferPool(session);
    if (status != noErr) goto done;

    CVPixelBufferRef pixel = NULL;
    if (pool) {
        status = CVPixelBufferPoolCreatePixelBuffer(kCFAllocatorDefault,
                                                    pool, &pixel);
    } else {
        status = CVPixelBufferCreate(kCFAllocatorDefault, 1280, 720,
                                     kCVPixelFormatType_32BGRA,
                                     image_attributes, &pixel);
    }
    printf("%s pixel buffer: %d\n", name, (int)status);
    if (status != noErr || !pixel) goto done;

    status = CVPixelBufferLockBaseAddress(pixel, 0);
    if (status == noErr) {
        uint8_t *base = CVPixelBufferGetBaseAddress(pixel);
        size_t stride = CVPixelBufferGetBytesPerRow(pixel);
        size_t height = CVPixelBufferGetHeight(pixel);
        if (base) {
            for (size_t y = 0; y < height; ++y) {
                uint8_t *row = base + y * stride;
                for (size_t x = 0; x < 1280; ++x) {
                    row[4 * x + 0] = (uint8_t)(x & 255);
                    row[4 * x + 1] = (uint8_t)(y & 255);
                    row[4 * x + 2] = 128;
                    row[4 * x + 3] = 255;
                }
            }
        } else {
            status = -1;
        }
        CVPixelBufferUnlockBaseAddress(pixel, 0);
    }
    if (status == noErr) {
        status = VTCompressionSessionEncodeFrame(
            session, pixel, CMTimeMake(0, 30), CMTimeMake(1, 30),
            NULL, NULL, NULL);
    }
    printf("%s encode submission: %d\n", name, (int)status);
    if (status == noErr) {
        status = VTCompressionSessionCompleteFrames(session, kCMTimeInvalid);
        printf("%s complete: %d; frames: %u; bytes: %zu; callback: %d\n",
               name, (int)status, result.frames, result.bytes,
               (int)result.callback_status);
    }
    CVPixelBufferRelease(pixel);

done:
    VTCompressionSessionInvalidate(session);
    CFRelease(session);
    CFRelease(image_attributes);
}

int main(void) {
    check("H.264", kCMVideoCodecType_H264);
    check("HEVC", kCMVideoCodecType_HEVC);
    return 0;
}
