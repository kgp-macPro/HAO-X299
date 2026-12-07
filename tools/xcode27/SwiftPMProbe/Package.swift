// swift-tools-version: 6.4
import PackageDescription

let package = Package(
    name: "SwiftPMProbe",
    products: [.executable(name: "SwiftPMProbe", targets: ["SwiftPMProbe"])],
    targets: [.executableTarget(name: "SwiftPMProbe")]
)
