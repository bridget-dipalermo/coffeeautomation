import Vision
import AppKit

// Usage: swift find_text.swift <image_path> <search_text>
// Prints "x,y" of the matching text in 0-1 normalized coords, or "NOT_FOUND"

guard CommandLine.arguments.count >= 3 else {
    print("NOT_FOUND")
    exit(1)
}

let imagePath = CommandLine.arguments[1]
let searchText = CommandLine.arguments[2].lowercased()

guard let image = NSImage(contentsOfFile: imagePath),
      let cgImage = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("NOT_FOUND")
    exit(1)
}

var found = false

let request = VNRecognizeTextRequest { (request, error) in
    guard let observations = request.results as? [VNRecognizedTextObservation] else { return }
    for obs in observations {
        guard let candidate = obs.topCandidates(1).first else { continue }
        if candidate.string.lowercased().contains(searchText) {
            let b = obs.boundingBox
            // Vision coords are bottom-left origin; flip Y for top-left
            let cx = b.midX
            let cy = 1.0 - b.midY
            print("\(cx),\(cy)")
            found = true
            return
        }
    }
}
request.recognitionLevel = .accurate

let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
try? handler.perform([request])

if !found {
    print("NOT_FOUND")
}
