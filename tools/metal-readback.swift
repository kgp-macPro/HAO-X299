import Darwin
import Foundation
import IOKit
import Metal

struct ProbeError: Error, CustomStringConvertible {
    let description: String
    init(_ message: String) { description = message }
}

func pciProperty(_ name: String, entry: io_registry_entry_t) -> UInt32? {
    guard let data = IORegistryEntryCreateCFProperty(entry, name as CFString, kCFAllocatorDefault, 0)?.takeRetainedValue() as? Data,
          data.count >= 4 else { return nil }
    return data.prefix(4).enumerated().reduce(0) { value, byte in
        value | (UInt32(byte.element) << (8 * byte.offset))
    }
}

func pciIdentity(for device: MTLDevice) -> (vendor: UInt32, device: UInt32)? {
    var entry = IOServiceGetMatchingService(kIOMainPortDefault, IORegistryEntryIDMatching(device.registryID))
    while entry != IO_OBJECT_NULL {
        if let vendor = pciProperty("vendor-id", entry: entry), let deviceID = pciProperty("device-id", entry: entry) {
            IOObjectRelease(entry)
            return (vendor, deviceID)
        }
        var parent: io_registry_entry_t = IO_OBJECT_NULL
        let result = IORegistryEntryGetParentEntry(entry, kIOServicePlane, &parent)
        IOObjectRelease(entry)
        if result != KERN_SUCCESS { return nil }
        entry = parent
    }
    return nil
}

let shaders = """
#include <metal_stdlib>
using namespace metal;
vertex float4 fullscreen(uint i [[vertex_id]]) {
    constexpr float2 p[] = { float2(-1,-1), float2(3,-1), float2(-1,3) };
    return float4(p[i], 0, 1);
}
fragment float4 magenta() { return float4(1, 0, 1, 1); }
kernel void pattern(device uint *out [[buffer(0)]], uint i [[thread_position_in_grid]]) {
    if (i < 64) out[i] = (i * 17u) ^ 0x12345678u;
}
"""

func probe() throws {
    let devices = MTLCopyAllDevices()
    for device in devices {
        let pci = pciIdentity(for: device).map { String(format: "%04x:%04x", $0.vendor, $0.device) } ?? "unknown"
        print("Metal device \(device.name), IORegistry ID \(String(device.registryID, radix: 16)), PCI \(pci)")
    }
    let radeon = devices.filter { device in
        guard let pci = pciIdentity(for: device) else { return false }
        return pci.vendor == 0x1002 && pci.device == 0x66af
    }
    guard radeon.count == 1, let device = radeon.first else {
        throw ProbeError("Expected one Metal device backed by PCI 1002:66af")
    }
    let library = try device.makeLibrary(source: shaders, options: nil)
    guard let vertex = library.makeFunction(name: "fullscreen"), let fragment = library.makeFunction(name: "magenta"),
          let kernel = library.makeFunction(name: "pattern"), let queue = device.makeCommandQueue(),
          let command = queue.makeCommandBuffer() else { throw ProbeError("Could not construct the test pipeline") }
    let pipeline = MTLRenderPipelineDescriptor()
    pipeline.vertexFunction = vertex
    pipeline.fragmentFunction = fragment
    pipeline.colorAttachments[0].pixelFormat = .rgba8Unorm
    let renderState = try device.makeRenderPipelineState(descriptor: pipeline)
    let computeState = try device.makeComputePipelineState(function: kernel)

    let side = 16
    let rowBytes = 256
    let textureInfo = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .rgba8Unorm, width: side, height: side, mipmapped: false)
    textureInfo.usage = .renderTarget
    textureInfo.storageMode = .private
    guard let texture = device.makeTexture(descriptor: textureInfo),
          let pixels = device.makeBuffer(length: side * rowBytes, options: .storageModeShared),
          let values = device.makeBuffer(length: 64 * MemoryLayout<UInt32>.stride, options: .storageModeShared) else {
        throw ProbeError("Could not allocate render and readback resources")
    }
    memset(pixels.contents(), 0, pixels.length)
    memset(values.contents(), 0, values.length)
    let size = MTLSize(width: side, height: side, depth: 1)
    let pass = MTLRenderPassDescriptor()
    pass.colorAttachments[0].texture = texture
    pass.colorAttachments[0].loadAction = .clear
    pass.colorAttachments[0].storeAction = .store
    pass.colorAttachments[0].clearColor = MTLClearColorMake(0, 0, 0, 1)
    guard let render = command.makeRenderCommandEncoder(descriptor: pass) else { throw ProbeError("Render encoder unavailable") }
    render.setRenderPipelineState(renderState)
    render.drawPrimitives(type: .triangle, vertexStart: 0, vertexCount: 3)
    render.endEncoding()
    guard let compute = command.makeComputeCommandEncoder() else { throw ProbeError("Compute encoder unavailable") }
    compute.setComputePipelineState(computeState)
    compute.setBuffer(values, offset: 0, index: 0)
    compute.dispatchThreads(MTLSize(width: 64, height: 1, depth: 1),
                            threadsPerThreadgroup: MTLSize(width: min(64, computeState.threadExecutionWidth), height: 1, depth: 1))
    compute.endEncoding()
    guard let blit = command.makeBlitCommandEncoder() else { throw ProbeError("Blit encoder unavailable") }
    blit.copy(from: texture, sourceSlice: 0, sourceLevel: 0, sourceOrigin: MTLOrigin(), sourceSize: size,
              to: pixels, destinationOffset: 0, destinationBytesPerRow: rowBytes, destinationBytesPerImage: side * rowBytes)
    blit.endEncoding()
    command.commit()
    command.waitUntilCompleted()
    guard command.status == .completed else { throw ProbeError("GPU command failed: \(String(describing: command.error))") }

    let rgba = pixels.contents().assumingMemoryBound(to: UInt8.self)
    for y in 0..<side {
        for x in 0..<side {
            let base = y * rowBytes + x * 4
            guard rgba[base] == 255, rgba[base + 1] == 0, rgba[base + 2] == 255, rgba[base + 3] == 255 else {
                throw ProbeError("Render readback mismatch at \(x),\(y)")
            }
        }
    }
    let words = values.contents().assumingMemoryBound(to: UInt32.self)
    for i in 0..<64 {
        guard words[i] == ((UInt32(i) * 17) ^ 0x12345678) else { throw ProbeError("Compute readback mismatch at \(i)") }
    }
    print("PASS Radeon VII PCI 1002:66af: 256 RGBA pixels and 64 compute words matched CPU expectations")
}

do {
    try probe()
} catch {
    FileHandle.standardError.write(Data("FAIL \(error)\n".utf8))
    exit(1)
}
