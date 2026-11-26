#define CL_TARGET_OPENCL_VERSION 120
#include <OpenCL/opencl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { WORDS = 256 };

static const char *kernel_source =
    "__kernel void readback(__global const uint *input, __global uint *output) {"
    "  size_t i = get_global_id(0);"
    "  output[i] = (input[i] * 1664525u + 1013904223u) ^ (uint)i;"
    "}";

static void check(cl_int status, const char *operation)
{
    printf("%s=%d\n", operation, status);
    fflush(stdout);
    if (status != CL_SUCCESS) {
        exit(1);
    }
}

static void show_build_log(cl_program program, cl_device_id device)
{
    char *log;
    size_t size;
    if (clGetProgramBuildInfo(program, device, CL_PROGRAM_BUILD_LOG, 0, NULL, &size) != CL_SUCCESS) {
        return;
    }
    log = calloc(size + 1, 1);
    if (log != NULL) {
        if (clGetProgramBuildInfo(program, device, CL_PROGRAM_BUILD_LOG, size, log, NULL) == CL_SUCCESS) {
            fprintf(stderr, "%s\n", log);
        }
        free(log);
    }
}

int main(int argc, char **argv)
{
    setvbuf(stdout, NULL, _IOLBF, 0);
    if (argc > 2) {
        fprintf(stderr, "Usage: %s [device name fragment]\n", argv[0]);
        return 2;
    }
    const char *name_filter = argc == 2 ? argv[1] : "Radeon VII";
    cl_uint platform_count = 0;
    check(clGetPlatformIDs(0, NULL, &platform_count), "clGetPlatformIDs count");
    printf("platforms=%u\n", platform_count);
    cl_platform_id *platforms = calloc(platform_count, sizeof(*platforms));
    if (platform_count == 0 || platforms == NULL) {
        return 2;
    }
    check(clGetPlatformIDs(platform_count, platforms, NULL), "clGetPlatformIDs values");
    cl_device_id chosen = NULL;
    for (cl_uint p = 0; p < platform_count; ++p) {
        char platform_name[512] = {0};
        char platform_version[512] = {0};
        check(clGetPlatformInfo(platforms[p], CL_PLATFORM_NAME, sizeof(platform_name),
                                platform_name, NULL), "clGetPlatformInfo name");
        check(clGetPlatformInfo(platforms[p], CL_PLATFORM_VERSION, sizeof(platform_version),
                                platform_version, NULL), "clGetPlatformInfo version");
        printf("platform[%u]=%s (%s)\n", p, platform_name, platform_version);
        cl_uint device_count = 0;
        cl_int status = clGetDeviceIDs(platforms[p], CL_DEVICE_TYPE_ALL, 0, NULL, &device_count);
        printf("clGetDeviceIDs count=%d devices=%u\n", status, device_count);
        if (status == CL_DEVICE_NOT_FOUND) {
            continue;
        }
        check(status, "clGetDeviceIDs");
        cl_device_id *devices = calloc(device_count, sizeof(*devices));
        if (devices == NULL) {
            return 2;
        }
        check(clGetDeviceIDs(platforms[p], CL_DEVICE_TYPE_ALL, device_count,
                             devices, NULL), "clGetDeviceIDs values");
        for (cl_uint d = 0; d < device_count; ++d) {
            cl_device_id device = devices[d];
            char name[512] = {0}, version[512] = {0}, driver[512] = {0};
            cl_device_type type = 0;
            cl_uint vendor_id = 0;
            cl_bool online = CL_FALSE, compiler = CL_FALSE, images = CL_FALSE;
            check(clGetDeviceInfo(device, CL_DEVICE_NAME, sizeof(name), name, NULL),
                  "clGetDeviceInfo name");
            check(clGetDeviceInfo(device, CL_DEVICE_TYPE, sizeof(type), &type, NULL),
                  "clGetDeviceInfo type");
            clGetDeviceInfo(device, CL_DEVICE_VERSION, sizeof(version), version, NULL);
            clGetDeviceInfo(device, CL_DRIVER_VERSION, sizeof(driver), driver, NULL);
            clGetDeviceInfo(device, CL_DEVICE_VENDOR_ID, sizeof(vendor_id), &vendor_id, NULL);
            clGetDeviceInfo(device, CL_DEVICE_AVAILABLE, sizeof(online), &online, NULL);
            clGetDeviceInfo(device, CL_DEVICE_COMPILER_AVAILABLE, sizeof(compiler), &compiler, NULL);
            clGetDeviceInfo(device, CL_DEVICE_IMAGE_SUPPORT, sizeof(images), &images, NULL);
            printf("device[%u:%u]=%s gpu=%d vendor=0x%x available=%d compiler=%d images=%d\n",
                   p, d, name, (type & CL_DEVICE_TYPE_GPU) != 0, vendor_id, online, compiler, images);
            printf("device_version=%s driver=%s\n", version, driver);
            if (chosen == NULL && strstr(name, name_filter) != NULL &&
                (argc == 2 || (type & CL_DEVICE_TYPE_GPU) != 0)) {
                chosen = device;
                printf("selected=%s\n", name);
            }
        }
        free(devices);
    }
    free(platforms);
    if (chosen == NULL) {
        fprintf(stderr, "No matching OpenCL device: %s\n", name_filter);
        return 3;
    }

    cl_uint input[WORDS];
    cl_uint output[WORDS] = {0};
    for (cl_uint i = 0; i < WORDS; ++i) {
        input[i] = i * 17u + 5u;
    }
    cl_int status;
    cl_context context = clCreateContext(NULL, 1, &chosen, NULL, NULL, &status);
    check(status, "clCreateContext");
    cl_command_queue queue = clCreateCommandQueue(context, chosen, 0, &status);
    check(status, "clCreateCommandQueue");
    cl_mem input_buffer = clCreateBuffer(context, CL_MEM_READ_ONLY | CL_MEM_COPY_HOST_PTR,
                                        sizeof(input), input, &status);
    check(status, "clCreateBuffer input");
    cl_mem output_buffer = clCreateBuffer(context, CL_MEM_WRITE_ONLY, sizeof(output), NULL, &status);
    check(status, "clCreateBuffer output");
    cl_program program = clCreateProgramWithSource(context, 1, &kernel_source, NULL, &status);
    check(status, "clCreateProgramWithSource");
    status = clBuildProgram(program, 1, &chosen, NULL, NULL, NULL);
    if (status != CL_SUCCESS) {
        show_build_log(program, chosen);
    }
    check(status, "clBuildProgram");
    cl_kernel kernel = clCreateKernel(program, "readback", &status);
    check(status, "clCreateKernel");
    check(clSetKernelArg(kernel, 0, sizeof(input_buffer), &input_buffer), "clSetKernelArg input");
    check(clSetKernelArg(kernel, 1, sizeof(output_buffer), &output_buffer), "clSetKernelArg output");
    size_t count = WORDS;
    check(clEnqueueNDRangeKernel(queue, kernel, 1, NULL, &count, NULL, 0, NULL, NULL),
          "clEnqueueNDRangeKernel");
    check(clEnqueueReadBuffer(queue, output_buffer, CL_TRUE, 0, sizeof(output),
                              output, 0, NULL, NULL), "clEnqueueReadBuffer");
    unsigned int mismatches = 0;
    for (cl_uint i = 0; i < WORDS; ++i) {
        cl_uint expected = (input[i] * 1664525u + 1013904223u) ^ i;
        if (output[i] != expected) {
            if (mismatches < 5) {
                fprintf(stderr, "word[%u]=0x%08x expected=0x%08x\n", i, output[i], expected);
            }
            ++mismatches;
        }
    }
    clReleaseKernel(kernel);
    clReleaseProgram(program);
    clReleaseMemObject(output_buffer);
    clReleaseMemObject(input_buffer);
    clReleaseCommandQueue(queue);
    clReleaseContext(context);
    printf("%s OpenCL readback: %u/%u words matched\n",
           mismatches == 0 ? "PASS" : "FAIL", WORDS - mismatches, WORDS);
    return mismatches == 0 ? 0 : 4;
}
