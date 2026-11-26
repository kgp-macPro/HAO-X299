#include <ApplicationServices/ApplicationServices.h>
#include <inttypes.h>
#include <OpenGL/OpenGL.h>
#include <OpenGL/gl.h>
#include <stdio.h>
#include <sys/types.h>
#include <unistd.h>

extern int csops(pid_t pid, unsigned int operation, void *buffer, size_t size);

static void choose(const char *label, const CGLPixelFormatAttribute attributes[])
{
    CGLPixelFormatObj pixel_format = NULL;
    GLint count = 0;
    CGLError error = CGLChoosePixelFormat(attributes, &pixel_format, &count);
    printf("%s: choose=%d formats=%d\n", label, error, count);
    if (pixel_format == NULL) {
        return;
    }
    CGLContextObj context = NULL;
    error = CGLCreateContext(pixel_format, NULL, &context);
    printf("%s: context=%d\n", label, error);
    if (error == kCGLNoError && context != NULL) {
        CGLSetCurrentContext(context);
        const GLubyte *driver = glGetString(GL_RENDERER);
        printf("%s: GL_RENDERER=%s\n", label, driver ? (const char *)driver : "(null)");
        CGLSetCurrentContext(NULL);
        CGLReleaseContext(context);
    }
    CGLReleasePixelFormat(pixel_format);
}

static void renderers(GLuint mask)
{
    CGLRendererInfoObj info = NULL;
    GLint count = 0;
    CGLError result = CGLQueryRendererInfo(mask, &info, &count);
    printf("renderer_query mask=0x%08x error=%d count=%d\n", mask, result, count);
    if (info == NULL) {
        return;
    }
    for (GLint index = 0; index < count; ++index) {
        GLint id = 0, accelerated = 0, online = 0;
        CGLDescribeRenderer(info, index, kCGLRPRendererID, &id);
        CGLDescribeRenderer(info, index, kCGLRPAccelerated, &accelerated);
        CGLDescribeRenderer(info, index, kCGLRPOnline, &online);
        printf("renderer[%d] id=0x%x accelerated=%d online=%d\n", index, id, accelerated, online);
    }
    CGLDestroyRendererInfo(info);
}

int main(void)
{
    uint32_t flags = 0;
    int error = csops(getpid(), 0, &flags, sizeof(flags));
    printf("cs_status=%d cs_flags=0x%08" PRIx32 "\n", error, flags);
    GLuint mask = CGDisplayIDToOpenGLDisplayMask(CGMainDisplayID());
    renderers(mask);

    const CGLPixelFormatAttribute unconstrained[] = {0};
    const CGLPixelFormatAttribute accelerated[] = {kCGLPFAAccelerated, 0};
    const CGLPixelFormatAttribute rgb8[] = {
        kCGLPFAAccelerated, kCGLPFAColorSize, 24, kCGLPFADisplayMask, mask, 0
    };
    const CGLPixelFormatAttribute rgb10[] = {
        kCGLPFAAccelerated, kCGLPFAColorSize, 30, kCGLPFADisplayMask, mask, 0
    };
    choose("default", unconstrained);
    choose("accelerated", accelerated);
    choose("accelerated rgb8 on main display", rgb8);
    choose("accelerated rgb10 on main display", rgb10);
    return 0;
}
