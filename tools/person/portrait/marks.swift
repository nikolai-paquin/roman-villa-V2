// Finds the points of a face in a picture with what the Mac brings along (Vision): marks.swift picture … -> one line of JSON for each: {file, w, h, box, parts: {name: [[x, y], …]}} in pixels from the top left.
import Vision; import AppKit; import Foundation
for f in CommandLine.arguments.dropFirst() {
  guard let i = NSImage(contentsOfFile: f), let c = i.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("{\"file\":\"\(f)\",\"none\":true}"); continue }
  let r = VNDetectFaceLandmarksRequest(); r.constellation = .constellation76Points; try? VNImageRequestHandler(cgImage: c, options: [:]).perform([r]); let W = Double(c.width), H = Double(c.height)
  guard let o = (r.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }), let l = o.landmarks else { print("{\"file\":\"\(f)\",\"none\":true}"); continue }
  let parts: [(String, VNFaceLandmarkRegion2D?)] = [("contour", l.faceContour), ("eyeL", l.leftEye), ("eyeR", l.rightEye), ("browL", l.leftEyebrow), ("browR", l.rightEyebrow), ("nose", l.nose), ("crest", l.noseCrest), ("median", l.medianLine), ("lips", l.outerLips), ("inner", l.innerLips), ("pupilL", l.leftPupil), ("pupilR", l.rightPupil)]
  let s = parts.compactMap { n, g in g.map { "\"\(n)\":[" + $0.pointsInImage(imageSize: CGSize(width: W, height: H)).map { String(format: "[%.2f,%.2f]", $0.x, H - $0.y) }.joined(separator: ",") + "]" } }.joined(separator: ",")
  let b = o.boundingBox; print("{\"file\":\"\(f)\",\"w\":\(c.width),\"h\":\(c.height),\"box\":[\(b.minX * W),\((1 - b.maxY) * H),\(b.width * W),\(b.height * H)],\"yaw\":\(o.yaw ?? 0),\"roll\":\(o.roll ?? 0),\"sure\":\(l.confidence),\"parts\":{\(s)}}")
}
