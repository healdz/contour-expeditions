import AVFoundation
// usage: mux video.mp4 music.m4a out.mp4  (copies both tracks without re-encoding)
let a = CommandLine.arguments.dropFirst().map { URL(fileURLWithPath: $0) }
let v = AVURLAsset(url: a[0]), m = AVURLAsset(url: a[1]), c = AVMutableComposition()
for (s, k) in [(v, AVMediaType.video), (m, .audio)] {
  try c.addMutableTrack(withMediaType: k, preferredTrackID: kCMPersistentTrackID_Invalid)!.insertTimeRange(CMTimeRange(start: .zero, duration: min(v.duration, s.duration)), of: s.tracks(withMediaType: k)[0], at: .zero) }
try? FileManager.default.removeItem(at: a[2])
let e = AVAssetExportSession(asset: c, presetName: AVAssetExportPresetPassthrough)!; e.shouldOptimizeForNetworkUse = true
try await e.export(to: a[2], as: .mp4)
