enum SampleError: Error { case sample }

@main struct Test {
    static func main() async {
        let stream = AsyncStream<(any Error)?> { continuation in
            continuation.finish()
        }
        var iterator = stream.makeAsyncIterator()
        if let maybeError = await iterator.next() {
            if let error = maybeError {
                print("error: \(error)")
            } else {
                print("inner-nil")
            }
        } else {
            print("outer-nil")
        }
    }
}
