enum SampleError: Error { case sample }

func show(_ label: String, _ value: (any Error)??) {
    let word = withUnsafeBytes(of: value) { raw in
        raw.load(as: UInt64.self)
    }
    print("\(label): size=\(MemoryLayout.size(ofValue: value)) word=\(word)")
}

show("outer-nil", nil)
show("inner-nil", .some(nil))
show("some-error", .some(.some(SampleError.sample)))
