#define main original_framebuffer_test
#include "framebuffer-readback.m"
#undef main

void RBEnableLiveFallback(void);
void RBTagFallbackPipeline(id<MTLRenderPipelineState> pipeline, id<MTLRenderPipelineState> fallback);

int main(void) {
    @autoreleasepool {
        id<MTLDevice> device=MTLCreateSystemDefaultDevice();
        if (![device.name isEqualToString:@"AMD Radeon VII"]) return 2;
        NSError *error=nil;
        id<MTLLibrary> library=[device newLibraryWithSource:@(source) options:nil error:&error];
        if(!library) {
            fprintf(stderr,"%s\n",error.localizedDescription.UTF8String);
            return 3;
        }
        id<MTLRenderPipelineState> adapted=pipeline(device,library,@"explicit_texture",MTLPixelFormatBGRA8Unorm);
        id<MTLRenderPipelineState> native=pipeline(device,library,@"base",MTLPixelFormatBGRA8Unorm);
        if(!adapted || !native) return 4;
        MTLTextureDescriptor *texture=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                                                                                    width:16 height:16 mipmapped:NO];
        texture.storageMode=MTLStorageModePrivate;
        texture.usage=MTLTextureUsageRenderTarget;
        id<MTLTexture> target=[device newTextureWithDescriptor:texture];
        id<MTLBuffer> pixels=[device newBufferWithLength:16*256 options:MTLResourceStorageModeShared];
        id<MTLCommandBuffer> command=[[device newCommandQueue] commandBuffer];
        MTLRenderPassDescriptor *pass=[MTLRenderPassDescriptor renderPassDescriptor];
        pass.colorAttachments[0].texture=target;
        pass.colorAttachments[0].loadAction=MTLLoadActionClear;
        pass.colorAttachments[0].storeAction=MTLStoreActionStore;
        pass.colorAttachments[0].clearColor=MTLClearColorMake(0,0,0,0);
        id<MTLRenderCommandEncoder> encoder=[command renderCommandEncoderWithDescriptor:pass];
        if(!encoder || !pixels || !RBInstallConcreteEncoderHooks(object_getClass(encoder)))return 5;
        RBEnableLiveFallback();
        RBTagPipeline(adapted,(RBDestinationRead){.color=YES,.colorAttachment=0,.colorSlot=0});
        RBTagFallbackPipeline(adapted,native);
        RBAttachConcreteEncoder(command,pass,encoder);
        [encoder setRenderPipelineState:adapted];
        // A non-indexed strip is outside the proven draw set and must use the native state.
        [encoder drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:3];
        [encoder endEncoding];
        id<MTLBlitCommandEncoder> read=[command blitCommandEncoder];
        [read copyFromTexture:target sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
                   sourceSize:MTLSizeMake(16,16,1) toBuffer:pixels destinationOffset:0
        destinationBytesPerRow:256 destinationBytesPerImage:4096];
        [read endEncoding];
        [command commit];
        [command waitUntilCompleted];
        if(command.status!=MTLCommandBufferStatusCompleted)return 6;
        unsigned bad=0;
        for(unsigned y=0;y<16;y++) for(unsigned x=0;x<16;x++){
            const uint8_t *pixel=(const uint8_t *)pixels.contents+y*256+x*4;
            bad+=(pixel[0]!=191 || pixel[1]!=64 || pixel[2]!=0 || pixel[3]!=255);
        }
        printf("unsupported_triangle_strip native_fallback mismatch=%u/256 destination_copies=%lu\n",
               bad,RBCompletedDestinationReads());
        return bad || RBCompletedDestinationReads() ? 7 : 0;
    }
}
