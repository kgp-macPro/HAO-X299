enum SampleError: Error { case sample }

@main struct Test {
    static func main() async {
        let stream = AsyncStream<(any Error)?> { continuation in
            continuation.yield(nil)
            continuation.yield(SampleError.sample)
            continuation.finish()
        }
        for await maybeError in stream {
            if let error = maybeError {
                print("error: \(error)")
            } else {
                print("inner-nil")
            }
        }
        print("outer-nil")
    }
}
