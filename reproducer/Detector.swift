import AVFAudio
import Foundation

// A sine follows a second-order recurrence. Keep the two preceding
// samples across AAC units. Exclude decoder warm-up and network gaps.
struct Detector {
    static let k = Float(2 * cos(2 * Double.pi * 997 / 48000))
    static let phase = (0..<480).map { i in
        let angle = Double(i) * 2 * .pi * 997 / 48000
        return SIMD2(Float(sin(angle)), Float(cos(angle)))
    }
    var last: UInt64?
    var timestamp: UInt32?
    var previous = SIMD2<Float>.zero, before = SIMD2<Float>.zero
    var consecutive = 0, usable = 0, gaps = 0, hits = 0, pairs = 0
    var streakHits = 0
    var lastHit: UInt64?
    var triggered = false
    var worst: Float = 0
    mutating func observe(_ pcm: AVAudioPCMBuffer, unit: UInt64, rtp: UInt32) -> String {
        let n = Int(pcm.frameLength)
        let data = pcm.floatChannelData!
        if let last, let timestamp, unit != last+1 || rtp != timestamp &+ 480 {
            gaps += 1
            consecutive = 0
            streakHits = 0
            lastHit = nil
            pairs = 0
        }
        last = unit
        timestamp = rtp
        var peak: Float = 0, offset = 0
        var left = SIMD2<Float>.zero, right = SIMD2<Float>.zero
        var energy: Float = 0
        for i in 0..<n {
            let now = SIMD2(data[0][i], data[1][i])
            if n == 480 {
                left += Self.phase[i] * now.x
                right += Self.phase[i] * now.y
            }
            let error = now - Self.k * previous + before
            let value = max(abs(error.x), abs(error.y))
            if value > peak { peak = value; offset = i }
            energy += now.x * now.x + now.y * now.y
            before = previous
            previous = now
        }
        let level = sqrt(energy/Float(n))
        let relative = peak/max(level, 1e-8)
        let purity = 2 * (left * left + right * right).sum() / max(energy * Float(n), 1e-16)
        if level > 0.00025 && purity > 0.85 && n == 480 {
            consecutive += 1
        } else {
            consecutive = 0
            streakHits = 0
            lastHit = nil
            pairs = 0
        }
        if consecutive > 12 {
            usable += 1
            worst = max(worst, relative)
            if relative > 0.08, lastHit.map({ unit > $0 + 1 }) ?? true {
                hits += 1
                streakHits += 1
                if let lastHit, unit-lastHit == 9 { pairs += 1 }
                lastHit = unit
                if pairs >= 3 { triggered = true }
            }
        }
        return "\(n),\(level),\(relative),\(offset),\(purity)"
    }
}
