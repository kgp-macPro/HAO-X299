#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <objc/message.h>
#include <math.h>
#import "DestinationRead.h"

static const char *source =
    "#include <metal_stdlib>\n"
    "using namespace metal;\n"
    "vertex float4 triangle(uint index [[vertex_id]]) {\n"
    "  constexpr float2 positions[] = {float2(-1,-1),float2(3,-1),float2(-1,3)};\n"
    "  return float4(positions[index],0,1);\n"
    "}\n"
    "fragment half4 base() { return half4(0,0.25,0.75,1); }\n"
    "half4 composite(half4 dst) {\n"
    "  return half4(0.5 + 0.25 * dst.b, 0.5 * dst.g, 0.5 * dst.b, 0.5 + 0.5 * dst.a);\n"
    "}\n"
    "fragment half4 fetch(half4 dst [[color(0)]]) { return composite(dst); }\n"
    "fragment half4 explicit_texture(float4 position [[position]], texture2d<half, access::read> dst [[texture(0)]]) {\n"
    "  return composite(dst.read(uint2(position.xy)));\n"
    "}\n";

static id<MTLRenderPipelineState> pipeline(id<MTLDevice> dev, id<MTLLibrary> lib,
                                            NSString *fragment, MTLPixelFormat format) {
    MTLRenderPipelineDescriptor *desc = [MTLRenderPipelineDescriptor new];
    desc.vertexFunction = [lib newFunctionWithName:@"triangle"];
    desc.fragmentFunction = [lib newFunctionWithName:fragment];
    desc.colorAttachments[0].pixelFormat = format;
    NSError *error = nil;
    id<MTLRenderPipelineState> state = [dev newRenderPipelineStateWithDescriptor:desc error:&error];
    if (!state) fprintf(stderr,"pipeline %s: %s\n",fragment.UTF8String,error.localizedDescription.UTF8String);
    return state;
}

static id<MTLRenderCommandEncoder> begin(id<MTLCommandBuffer> command, id<MTLTexture> texture,
                                         MTLLoadAction load) {
    MTLRenderPassDescriptor *desc = [MTLRenderPassDescriptor renderPassDescriptor];
    desc.colorAttachments[0].texture = texture;
    desc.colorAttachments[0].loadAction = load;
    desc.colorAttachments[0].storeAction = MTLStoreActionStore;
    desc.colorAttachments[0].clearColor = MTLClearColorMake(0,0,0,0);
    return [command renderCommandEncoderWithDescriptor:desc];
}

static unsigned run(id<MTLDevice> dev, id<MTLCommandQueue> queue, id<MTLRenderPipelineState> base,
                    id<MTLRenderPipelineState> composite, MTLPixelFormat format, BOOL useCopy, unsigned replay) {
    NSUInteger width = 16, height = 16, stride = 256;
    MTLTextureDescriptor *texture = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format
                                     width:width height:height mipmapped:NO];
    texture.storageMode = MTLStorageModePrivate;
    texture.usage = MTLTextureUsageRenderTarget | MTLTextureUsageShaderRead;
    id<MTLTexture> target = [dev newTextureWithDescriptor:texture];
    id<MTLTexture> destinationCopy = useCopy ? [dev newTextureWithDescriptor:texture] : nil;
    id<MTLBuffer> pixels = [dev newBufferWithLength:height*stride options:MTLResourceStorageModeShared];
    id<MTLCommandBuffer> command = [queue commandBuffer];
    id<MTLRenderCommandEncoder> render = begin(command,target,MTLLoadActionClear);
    if (!target || !pixels || !render || (useCopy && !destinationCopy)) return UINT_MAX;
    if (replay) {
        MTLRenderPassDescriptor *desc = [MTLRenderPassDescriptor renderPassDescriptor];
        desc.colorAttachments[0].texture = target;
        desc.colorAttachments[0].loadAction = MTLLoadActionClear;
        desc.colorAttachments[0].storeAction = MTLStoreActionStore;
        desc.colorAttachments[0].clearColor = MTLClearColorMake(0,0,0,0);
        RBTagPipeline(composite,(RBDestinationRead){.color=YES,.colorAttachment=0,.colorSlot=0});
        if (replay == 1) {
            render=RBWrapRenderEncoder(command,desc,render);
        } else {
            static BOOL installed;
            if (!installed) {
                if (!RBInstallConcreteEncoderHooks(object_getClass(render))) return UINT_MAX;
                installed=YES;
            }
            RBAttachConcreteEncoder(command,desc,render);
        }
    }
    [render setRenderPipelineState:base];
    [render setScissorRect:(MTLScissorRect){0,0,width/2,height}];
    [render drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];

    if (useCopy && !replay) {
        [render endEncoding];
        id<MTLBlitCommandEncoder> copy = [command blitCommandEncoder];
        [copy copyFromTexture:target sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
                   sourceSize:MTLSizeMake(width,height,1) toTexture:destinationCopy destinationSlice:0 destinationLevel:0
            destinationOrigin:MTLOriginMake(0,0,0)];
        [copy endEncoding];
        render = begin(command,target,MTLLoadActionLoad);
        [render setFragmentTexture:destinationCopy atIndex:0];
    }
    [render setRenderPipelineState:composite];
    [render setScissorRect:(MTLScissorRect){0,0,width,height}];
    [render drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
    [render endEncoding];
    id<MTLBlitCommandEncoder> readback = [command blitCommandEncoder];
    [readback copyFromTexture:target sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
                   sourceSize:MTLSizeMake(width,height,1) toBuffer:pixels destinationOffset:0
        destinationBytesPerRow:stride destinationBytesPerImage:stride*height];
    [readback endEncoding];
    [command commit];
    [command waitUntilCompleted];
    if (command.status != MTLCommandBufferStatusCompleted) {
        fprintf(stderr,"command buffer: %s\n",command.error.localizedDescription.UTF8String);
        return UINT_MAX;
    }

    unsigned mismatches=0;
    float first[4]={0},last[4]={0};
    BOOL byteFormat = format == MTLPixelFormatBGRA8Unorm;
    const uint8_t *raw = pixels.contents;
    for (NSUInteger y=0; y<height; y++) {
        for (NSUInteger x=0; x<width; x++) {
            float input[4] = {0,0,0,0};
            if (x<width/2) {
                input[1] = byteFormat ? 64.0/255 : .25;
                input[2] = byteFormat ? 191.0/255 : .75;
                input[3] = 1;
            }
            float expected[] = {.5f + .25f*input[2], .5f*input[1], .5f*input[2], .5f + .5f*input[3]};
            float actual[4];
            for (unsigned i=0; i<4; i++) {
                if (byteFormat) {
                    actual[i] = raw[y*stride+x*4+(i<3?2-i:i)]/255.0f;
                } else {
                    _Float16 h;
                    memcpy(&h,raw+y*stride+x*8+i*2,2);
                    actual[i] = h;
                }
            }
            if (x==0 && y==0) memcpy(first,actual,sizeof(first));
            if (x==width-1 && y==0) memcpy(last,actual,sizeof(last));
            for (unsigned i=0;i<4;i++) {
                if (!isfinite(actual[i]) || fabsf(actual[i]-expected[i]) > (byteFormat ? .0041f : .0006f)) {
                    mismatches++;
                    break;
                }
            }
        }
    }
    printf("mode=%s fmt=%lu mismatch=%u/%lu left=%.4f,%.4f,%.4f,%.4f right=%.4f,%.4f,%.4f,%.4f\n",
           replay==2?"concrete-encoder":replay?"encoder-replay":useCopy?"explicit-destination":"framebuffer-input",format,mismatches,width*height,
           first[0],first[1],first[2],first[3],last[0],last[1],last[2],last[3]);
    return mismatches;
}

int main(void) {
    @autoreleasepool {
        id<MTLDevice> dev = MTLCreateSystemDefaultDevice();
        if (![dev.name isEqualToString:@"AMD Radeon VII"]) {
            fprintf(stderr,"Expected AMD Radeon VII, got %s\n",dev.name.UTF8String ?: "none");
            return 2;
        }
        SEL selector = sel_registerName("isFramebufferReadSupported");
        BOOL hasSelector = [dev respondsToSelector:selector];
        printf("device=%s registry=0x%llx supportsFramebufferRead=%s\n",dev.name.UTF8String,dev.registryID,
               hasSelector ? (((BOOL(*)(id,SEL))objc_msgSend)(dev,selector)?"yes":"no") : "unknown");
        id<MTLCommandQueue> queue = [dev newCommandQueue];
        NSError *error = nil;
        NSString *all = @(source);
        NSRange fetchLine = [all rangeOfString:@"fragment half4 fetch("];
        NSRange explicitLine = [all rangeOfString:@"fragment half4 explicit_texture("];
        NSString *common = [all stringByReplacingCharactersInRange:NSMakeRange(fetchLine.location,explicitLine.location-fetchLine.location) withString:@""];
        id<MTLLibrary> explicit = [dev newLibraryWithSource:common options:nil error:&error];
        if (!explicit) {
            fprintf(stderr,"explicit-destination library: %s\n",error.localizedDescription.UTF8String);
            return 3;
        }
        error = nil;
        id<MTLLibrary> framebuffer = [dev newLibraryWithSource:all options:nil error:&error];
        if (!framebuffer) fprintf(stderr,"framebuffer-input library: %s\n",error.localizedDescription.UTF8String);
        unsigned failure = 0;
        for (NSNumber *num in @[@(MTLPixelFormatBGRA8Unorm),@(MTLPixelFormatRGBA16Float)]) {
            MTLPixelFormat format = num.unsignedIntegerValue;
            id<MTLRenderPipelineState> base = pipeline(dev,explicit,@"base",format);
            id<MTLRenderPipelineState> copy = pipeline(dev,explicit,@"explicit_texture",format);
            if (!base || !copy) {
                failure++;
                continue;
            }
            if (run(dev,queue,base,copy,format,YES,NO)) failure++;
            if (run(dev,queue,base,copy,format,YES,1)) failure++;
            if (run(dev,queue,base,copy,format,YES,2)) failure++;
            if (!framebuffer || !base) continue;
            id<MTLRenderPipelineState> fetch = pipeline(dev,framebuffer,@"fetch",format);
            if (fetch) run(dev,queue,base,fetch,format,NO,NO);
        }
        printf("replayed_destination_reads=%lu\n",RBCompletedDestinationReads());
        return failure || RBCompletedDestinationReads()!=4 ? 4 : 0;
    }
}
