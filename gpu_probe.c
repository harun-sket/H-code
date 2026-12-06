#include <stdio.h>
#include <dlfcn.h>
#include <stddef.h>

typedef int cl_int;
typedef unsigned int cl_uint;
typedef unsigned long long cl_ulong;
typedef void* cl_platform_id;
typedef void* cl_device_id;

int main() {
    const char* paths[] = {
        "/vendor/lib64/libOpenCL.so",
        "/system/lib64/libOpenCL.so",
        "/system/vendor/lib64/libOpenCL.so",
        "/vendor/lib64/egl/libGLES_mali.so",
        "libOpenCL.so", NULL
    };
    void* h = NULL;
    for (int i = 0; paths[i]; i++) {
        h = dlopen(paths[i], RTLD_NOW);
        if (h) { printf("LOADED: %s\n", paths[i]); break; }
        else   { printf("fail  : %s\n", paths[i]); }
    }
    if (!h) { printf("\nBLOCKED: %s\n", dlerror()); return 1; }

    cl_int (*getPlatformIDs)(cl_uint, cl_platform_id*, cl_uint*) = dlsym(h, "clGetPlatformIDs");
    cl_int (*getPlatformInfo)(cl_platform_id, cl_uint, size_t, void*, size_t*) = dlsym(h, "clGetPlatformInfo");
    cl_int (*getDeviceIDs)(cl_platform_id, cl_ulong, cl_uint, cl_device_id*, cl_uint*) = dlsym(h, "clGetDeviceIDs");
    cl_int (*getDeviceInfo)(cl_device_id, cl_uint, size_t, void*, size_t*) = dlsym(h, "clGetDeviceInfo");

    cl_platform_id p[4]; cl_uint np = 0;
    cl_int e = getPlatformIDs(4, p, &np);
    printf("platforms=%u err=%d\n", np, e);
    if (e != 0 || np == 0) return 1;

    char name[256];
    getPlatformInfo(p[0], 0x0902, sizeof(name), name, NULL);
    printf("PLATFORM: %s\n", name);

    cl_device_id d[8]; cl_uint nd = 0;
    e = getDeviceIDs(p[0], 0xFFFFFFFF, 8, d, &nd);
    printf("devices=%u err=%d\n", nd, e);

    for (cl_uint i = 0; i < nd; i++) {
        char dn[256] = {0}, dv[256] = {0};
        cl_uint cu = 0; cl_ulong mem = 0; cl_ulong type = 0;
        getDeviceInfo(d[i], 0x102B, sizeof(dn), dn, NULL);
        getDeviceInfo(d[i], 0x102F, sizeof(dv), dv, NULL);
        getDeviceInfo(d[i], 0x1002, sizeof(cu), &cu, NULL);
        getDeviceInfo(d[i], 0x101F, sizeof(mem), &mem, NULL);
        getDeviceInfo(d[i], 0x1001, sizeof(type), &type, NULL);
        printf("\nDEVICE %u: %s\n  version : %s\n  type    : %s\n  compute units: %u\n  global mem   : %llu MB\n",
               i, dn, dv,
               (type & 4) ? "GPU" : ((type & 2) ? "CPU" : "other"),
               cu, mem / (1024*1024));
    }
    return 0;
}
