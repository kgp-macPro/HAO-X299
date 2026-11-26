#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <MetalPerformanceShadersGraph/MetalPerformanceShadersGraph.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static int testHeap(id<MTLDevice> device, BOOL shared)
{
    MTLHeapDescriptor *descriptor = [MTLHeapDescriptor new];
    descriptor.size = 64 * 1024;
    descriptor.type = MTLHeapTypePlacement;
    descriptor.storageMode = shared ? MTLStorageModeShared : MTLStorageModePrivate;
    printf("newHeap size=%zu type=%ld storage=%lu\n", (size_t)descriptor.size,
           (long)descriptor.type, (unsigned long)descriptor.storageMode);
    id<MTLHeap> heap = [device newHeapWithDescriptor:descriptor];
    if (!heap) return 3;

    uint32_t values[64];
    for (unsigned i = 0; i < 64; i++) values[i] = 0xcafe0000u + i;
    MTLResourceOptions options = shared ? MTLResourceStorageModeShared : MTLResourceStorageModePrivate;
    id<MTLBuffer> target = [heap newBufferWithLength:sizeof(values) options:options offset:0];
    id<MTLBuffer> input = [device newBufferWithBytes:values length:sizeof(values)
                                           options:MTLResourceStorageModeShared];
    id<MTLBuffer> readback = [device newBufferWithLength:sizeof(values) options:MTLResourceStorageModeShared];
    id<MTLCommandBuffer> command = [[device newCommandQueue] commandBuffer];
    if (!target || !input || !readback || !command) return 4;
    id<MTLBlitCommandEncoder> blit = [command blitCommandEncoder];
    [blit copyFromBuffer:input sourceOffset:0 toBuffer:target destinationOffset:0 size:sizeof(values)];
    [blit copyFromBuffer:target sourceOffset:0 toBuffer:readback destinationOffset:0 size:sizeof(values)];
    [blit endEncoding];
    [command commit];
    [command waitUntilCompleted];
    if (command.status != MTLCommandBufferStatusCompleted || memcmp(readback.contents, values, sizeof(values)))
        return 5;
    puts("PASS heap blit round-trip, 64/64 words");
    return 0;
}

static int testGraph(id<MTLDevice> device)
{
    MPSGraph *graph = [MPSGraph new];
    MPSGraphTensor *input = [graph placeholderWithShape:@[@64] dataType:MPSDataTypeFloat32 name:@"input"];
    MPSGraphTensor *square = [graph multiplicationWithPrimaryTensor:input secondaryTensor:input name:@"square"];
    MPSGraphTensor *sum = [graph additionWithPrimaryTensor:square secondaryTensor:input name:@"sum"];
    float values[64], result[64];
    for (unsigned i = 0; i < 64; i++) values[i] = (float)i;
    MPSGraphDevice *graphDevice = [MPSGraphDevice deviceWithMTLDevice:device];
    NSData *bytes = [NSData dataWithBytes:values length:sizeof(values)];
    MPSGraphTensorData *tensor = [[MPSGraphTensorData alloc] initWithDevice:graphDevice
                                                                      data:bytes shape:@[@64]
                                                                  dataType:MPSDataTypeFloat32];
    printf("run MPSGraph with Radeon command queue\n");
    NSDictionary *outputs = [graph runWithMTLCommandQueue:[device newCommandQueue] feeds:@{input: tensor}
                                             targetTensors:@[sum] targetOperations:nil];
    MPSGraphTensorData *output = outputs[sum];
    if (!output) return 6;
    [output.mpsndarray readBytes:result strideBytes:nil];
    for (unsigned i = 0; i < 64; i++) {
        if (result[i] != values[i] * values[i] + values[i]) return 7;
    }
    puts("PASS MPSGraph, 64/64 floats");
    return 0;
}

int main(int argc, char **argv)
{
    @autoreleasepool {
        setbuf(stdout, NULL);
        if (argc != 2) return 2;
        id<MTLDevice> radeon = nil;
        for (id<MTLDevice> device in MTLCopyAllDevices()) {
            if ([device.name isEqualToString:@"AMD Radeon VII"]) radeon = device;
        }
        if (!radeon) return 8;
        printf("device=%s registryID=0x%llx hasUnifiedMemory=%d\n",
               radeon.name.UTF8String, radeon.registryID, radeon.hasUnifiedMemory);
        if (!strcmp(argv[1], "graph")) return testGraph(radeon);
        if (!strcmp(argv[1], "shared")) return testHeap(radeon, YES);
        if (!strcmp(argv[1], "private")) return testHeap(radeon, NO);
        return 2;
    }
}
