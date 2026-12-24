import AVFoundation
import CoreGraphics
import CoreText
import ImageIO
import Foundation
import UniformTypeIdentifiers
// usage: compose edl.json out.mp4 [still times…]
struct Clip: Codable { var src: String; var i: Double; var o: Double; var d: Double; var xf: Double? }
struct Cap: Codable { var t0: Double; var t1: Double; var title: String; var sub: String }
struct Touch: Codable { var clip: Int; var pts: [[Double]] }   // [srcTime, x, y] with x,y as 0…1 of the screen
struct EDL: Codable { var w: Int; var h: Int; var fps: Int; var assets: String; var phone: [Double]; var text: [Double]; var titleSize: Double; var subSize: Double
  var intro: Double; var end: Double; var clips: [Clip]; var caps: [Cap]; var touches: [Touch] }
let args = CommandLine.arguments
let e = try JSONDecoder().decode(EDL.self, from: Data(contentsOf: URL(fileURLWithPath: args[1])))
let W = CGFloat(e.w), H = CGFloat(e.h), cs = CGColorSpace(name: CGColorSpace.sRGB)!
func img(_ p: String) -> CGImage { CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil)!, 0, nil)! }
let bg = img("\(e.assets)/bg-\(e.w)x\(e.h).png"), logo = img("\(e.assets)/logo.png")
func font(_ f: String, _ s: CGFloat) -> CTFont {
  let d = CTFontManagerCreateFontDescriptorsFromURL(URL(fileURLWithPath: "\(e.assets)/\(f).ttf") as CFURL) as! [CTFontDescriptor]
  return CTFontCreateWithFontDescriptor(d[0], s, nil) }
func col(_ h: Int, _ a: CGFloat = 1) -> CGColor { CGColor(srgbRed: CGFloat(h>>16&255)/255, green: CGFloat(h>>8&255)/255, blue: CGFloat(h&255)/255, alpha: a) }
let ink = 0x1f2326, red = 0xc8553d, muted = 0x565b60
func ease(_ x: Double) -> CGFloat { let t = max(0, min(1, x)); return CGFloat(1 - pow(1 - t, 3)) }

// Reads a recording forward, holding the latest frame at or before a time.
final class Src {
  let asset: AVURLAsset; var r: AVAssetReader!; var o: AVAssetReaderTrackOutput!; var cur: CGImage?; var next: (Double, CVPixelBuffer)?; var last = -1.0
  init(_ p: String) { asset = AVURLAsset(url: URL(fileURLWithPath: p)) }
  func open(_ t: Double) { r = try! AVAssetReader(asset: asset); let tr = asset.tracks(withMediaType: .video)[0]
    o = AVAssetReaderTrackOutput(track: tr, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    r.timeRange = CMTimeRange(start: CMTime(seconds: max(0, t - 3), preferredTimescale: 6000), end: .positiveInfinity); r.add(o); r.startReading(); cur = nil; next = nil; pull() }
  func pull() { while let s = o.copyNextSampleBuffer() { if let b = CMSampleBufferGetImageBuffer(s) { next = (CMSampleBufferGetPresentationTimeStamp(s).seconds, b); return } }; next = nil }
  func cg(_ b: CVPixelBuffer) -> CGImage { CVPixelBufferLockBaseAddress(b, .readOnly); defer { CVPixelBufferUnlockBaseAddress(b, .readOnly) }
    let c = CGContext(data: CVPixelBufferGetBaseAddress(b), width: CVPixelBufferGetWidth(b), height: CVPixelBufferGetHeight(b), bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(b), space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)!
    return c.makeImage()! }
  func at(_ t: Double) -> CGImage? { if r == nil || t < last - 0.001 { open(t) }; last = t
    var b: CVPixelBuffer?; while let n = next, n.0 <= t { b = n.1; pull() }
    if cur == nil && b == nil, let n = next { b = n.1 }
    if let b = b { cur = cg(b) }; return cur }
}
// Clip start times on the output timeline.
var starts: [Double] = []; var tt = e.intro; for c in e.clips { starts.append(tt); tt += c.d }
let bodyEnd = tt, total = bodyEnd + e.end
let srcs = e.clips.map { Src("\(e.assets)/rec/\($0.src)") }
func srcTime(_ k: Int, _ t: Double) -> Double { let c = e.clips[k]; return c.i + (c.o - c.i) * max(0, min(1, (t - starts[k]) / c.d)) }

func line(_ c: CGContext, _ s: String, _ f: CTFont, _ color: CGColor, x: CGFloat, y: CGFloat, center: Bool, kern: CGFloat = 0) {
  let a = NSAttributedString(string: s, attributes: [kCTFontAttributeName as NSAttributedString.Key: f, kCTForegroundColorAttributeName as NSAttributedString.Key: color, kCTKernAttributeName as NSAttributedString.Key: kern])
  let l = CTLineCreateWithAttributedString(a); let w = CGFloat(CTLineGetTypographicBounds(l, nil, nil, nil))
  // soft white halo, like the website, so map lines never run through the words
  c.saveGState(); c.textPosition = CGPoint(x: center ? x - w/2 : x, y: H - y); CTLineDraw(l, c); c.restoreGState() }
func halo(_ c: CGContext, _ r: CGRect, _ a: CGFloat) { c.saveGState(); c.setAlpha(a); c.setShadow(offset: .zero, blur: 60, color: col(0xffffff)); c.setFillColor(col(0xffffff))
  for _ in 0..<2 { c.addPath(CGPath(roundedRect: r, cornerWidth: 40, cornerHeight: 40, transform: nil)); c.fillPath() }; c.restoreGState() }
func wrap(_ s: String, _ f: CTFont, _ maxW: CGFloat) -> [String] { var out: [String] = [], cur = ""
  for w in s.split(separator: " ") { let n = cur.isEmpty ? String(w) : cur + " " + w
    let l = CTLineCreateWithAttributedString(NSAttributedString(string: n, attributes: [kCTFontAttributeName as NSAttributedString.Key: f]))
    if CGFloat(CTLineGetTypographicBounds(l, nil, nil, nil)) > maxW && !cur.isEmpty { out.append(cur); cur = String(w) } else { cur = n } }
  out.append(cur); return out }

let fT = font("oswald", CGFloat(e.titleSize)), fS = font("inter", CGFloat(e.subSize))
let fBig = font("oswald", min(W, H) * 0.088), fMid = font("inter", min(W, H) * 0.036), fTag = font("oswald", min(W, H) * 0.030)
let centered = e.text[3] == 1
func card(_ c: CGContext, _ a: CGFloat, _ lines: [String], _ sub: String, _ tag: String?) {
  guard a > 0 else { return }; c.saveGState(); c.setAlpha(a); c.beginTransparencyLayer(auxiliaryInfo: nil)
  let u = min(W, H); let lh = u * 0.115, L = u * 0.2; let block = L + u*0.07 + lh * CGFloat(lines.count) + u*0.06; var y = (H - block)/2
  halo(c, CGRect(x: W/2 - u*0.36, y: H - y - block - u*0.02, width: u*0.72, height: block + u*0.04), 1)
  c.draw(logo, in: CGRect(x: W/2 - L/2, y: H - y - L, width: L, height: L)); y += L + u*0.07 + u*0.07
  for l in lines { line(c, l.uppercased(), fBig, col(ink), x: W/2, y: y, center: true, kern: 1); y += lh }
  if sub.isEmpty { y -= u*0.065 } else { line(c, sub, fMid, col(muted), x: W/2, y: y - u*0.03, center: true) }
  if let t = tag { line(c, t, fTag, col(red), x: W/2, y: y + u*0.04, center: true, kern: 2) }
  if tag != nil { line(c, "Map data © OpenStreetMap contributors · Elevation: Copernicus DEM", font("inter", u*0.02), col(muted), x: W/2, y: H - u*0.05, center: true) }
  c.endTransparencyLayer(); c.restoreGState() }

func draw(_ c: CGContext, _ t: Double) {
  c.interpolationQuality = .high
  c.draw(bg, in: CGRect(x: 0, y: 0, width: W, height: H))
  card(c, ease((t + 0.1) / 0.4) * (1 - ease((t - e.intro + 0.35) / 0.35)), ["Your trip,", "in your pocket"], "The Contour Expeditions app", nil)
  card(c, ease((t - bodyEnd - 0.25) / 0.45), ["Contour", "Expeditions"], "", "CONTOUR-EXPEDITIONS.COM")
  // phone
  let up = ease((t - e.intro + 0.3) / 0.6), down = pow(max(0, min(1, (t - bodyEnd) / 0.4)), 2)
  if up > 0 && down < 1 {
    let pw = CGFloat(e.phone[2]), ph = pw * 2622/1206, px = CGFloat(e.phone[0]), top = CGFloat(e.phone[1]) + (1 - up) * H + CGFloat(down) * H
    let r = CGRect(x: px, y: H - top - ph, width: pw, height: ph), rad = pw * 0.155, b = pw * 0.026
    c.saveGState(); c.setShadow(offset: CGSize(width: 0, height: -14), blur: 50, color: col(0x1f2326, 0.35)); c.setFillColor(col(0x15181a))
    c.addPath(CGPath(roundedRect: r.insetBy(dx: -b, dy: -b), cornerWidth: rad + b, cornerHeight: rad + b, transform: nil)); c.fillPath(); c.restoreGState()
    c.saveGState(); c.addPath(CGPath(roundedRect: r, cornerWidth: rad, cornerHeight: rad, transform: nil)); c.clip()
    var k = 0; for j in e.clips.indices where t >= starts[j] { k = j }
    if let xf = e.clips[k].xf, k > 0, t - starts[k] < xf {
      if let p = srcs[k-1].cur { c.draw(p, in: r) }; c.setAlpha(CGFloat(max(0, (t - starts[k]) / xf))) }
    if let f = srcs[k].at(srcTime(k, t)) { c.draw(f, in: r) }; c.setAlpha(1)
    let iw = pw * 0.236, ih = pw * 0.0915; c.setFillColor(col(0)); c.addPath(CGPath(roundedRect: CGRect(x: r.midX - iw/2, y: r.maxY - pw*0.0345 - ih, width: iw, height: ih), cornerWidth: ih/2, cornerHeight: ih/2, transform: nil)); c.fillPath()
    let s = srcTime(k, t)
    for q in e.touches where q.clip == k { let a = q.pts.first!, z = q.pts.last!
      let rate = max(0.05, (e.clips[k].o - e.clips[k].i) / e.clips[k].d)
      let pre = (a[0] - s) / rate, post = (s - z[0]) / rate   // seconds on the output timeline
      if pre < 0.28 && post < 0.35 { var x = a[1], y = a[2]
        for m in 1..<max(1, q.pts.count) where s >= q.pts[m-1][0] { let p = q.pts[m-1], n = q.pts[m]; let f = min(1, (s - p[0]) / max(0.001, n[0] - p[0])); x = p[1] + (n[1]-p[1])*f; y = p[2] + (n[2]-p[2])*f }
        let al = min(1, (0.28 - pre) / 0.15, (0.35 - post) / 0.2), press = pre <= 0 ? 0.82 : 1.0, d = pw * 0.12 * CGFloat(press)
        let R = CGRect(x: r.minX + CGFloat(x)*pw - d/2, y: r.maxY - CGFloat(y)*ph - d/2, width: d, height: d)
        c.setFillColor(col(red, 0.45 * CGFloat(al))); c.fillEllipse(in: R); c.setStrokeColor(col(0xffffff, 0.95 * CGFloat(al))); c.setLineWidth(pw*0.007); c.strokeEllipse(in: R) } }
    c.restoreGState()
  }
  for q in e.caps { let a = ease((t - q.t0) / 0.35) * (1 - ease((t - q.t1 + 0.25) / 0.25)); if a <= 0 || t > q.t1 { continue }
    let x = CGFloat(e.text[0]), w = CGFloat(e.text[2]); var y = CGFloat(e.text[1]) + (1 - ease((t - q.t0) / 0.45)) * 24
    let tl = wrap(q.title.uppercased(), fT, w), sl = wrap(q.sub, fS, w), th = CGFloat(e.titleSize) * 1.18, sh = CGFloat(e.subSize) * 1.4
    c.saveGState(); c.setAlpha(a); c.beginTransparencyLayer(auxiliaryInfo: nil)
    let bh = th * CGFloat(tl.count) + sh * CGFloat(sl.count) + 20
    halo(c, CGRect(x: centered ? x - w/2 : x - 24, y: H - y - bh + th * 0.85, width: centered ? w : w + 24, height: bh), 1)
    for l in tl { line(c, l, fT, col(ink), x: x, y: y, center: centered, kern: 0.5); y += th }
    y -= th - sh * 1.15; for l in sl { line(c, l, fS, col(muted), x: x, y: y, center: centered); y += sh }
    c.endTransparencyLayer(); c.restoreGState() }
}
func ctx(_ p: UnsafeMutableRawPointer?, _ row: Int) -> CGContext { CGContext(data: p, width: e.w, height: e.h, bitsPerComponent: 8, bytesPerRow: row, space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)! }
print("total \(total)s; clip starts \(starts); body ends \(bodyEnd)")
if args.count > 3 { for a in args[3...] { let c = ctx(nil, 0); draw(c, Double(a)!)
    let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: "\(args[2])-\(a).png") as CFURL, UTType.png.identifier as CFString, 1, nil)!; CGImageDestinationAddImage(d, c.makeImage()!, nil); CGImageDestinationFinalize(d) }; exit(0) }
try? FileManager.default.removeItem(atPath: args[2])
let wr = try AVAssetWriter(outputURL: URL(fileURLWithPath: args[2]), fileType: .mp4); wr.shouldOptimizeForNetworkUse = true
let inp = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: e.w, AVVideoHeightKey: e.h,
  AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2, AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2, AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2],
  AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: Int(ProcessInfo.processInfo.environment["BITRATE"] ?? "") ?? 6_500_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel]])
let ad = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: inp, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: e.w, kCVPixelBufferHeightKey as String: e.h])
wr.add(inp); wr.startWriting(); wr.startSession(atSourceTime: .zero)
for n in 0..<Int((total * Double(e.fps)).rounded()) { autoreleasepool { while !inp.isReadyForMoreMediaData { usleep(2000) }
  var pb: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, ad.pixelBufferPool!, &pb); CVPixelBufferLockBaseAddress(pb!, [])
  draw(ctx(CVPixelBufferGetBaseAddress(pb!), CVPixelBufferGetBytesPerRow(pb!)), Double(n) / Double(e.fps)); CVPixelBufferUnlockBaseAddress(pb!, [])
  ad.append(pb!, withPresentationTime: CMTime(value: CMTimeValue(n), timescale: CMTimeScale(e.fps))) } }
inp.markAsFinished(); let sem = DispatchSemaphore(value: 0); wr.finishWriting { sem.signal() }; sem.wait(); print("wrote", wr.status == .completed, wr.error as Any)
