// Standalone stimulus for an authorised High Performance screen-sharing test.
// No input, screen capture, network access, login, volume or sample-rate changes.
import AVFAudio
import CoreAudio
import Foundation
import Synchronization

struct Stop: Error, CustomStringConvertible {
    let description: String
    init(_ message: String) { description = message }
}

func address(_ selector: AudioObjectPropertySelector) -> AudioObjectPropertyAddress {
    .init(mSelector: selector, mScope: kAudioObjectPropertyScopeGlobal,
          mElement: kAudioObjectPropertyElementMain)
}

func read<T>(_ id: AudioObjectID, _ selector: AudioObjectPropertySelector, _ initial: T) throws -> T {
    var a = address(selector), result = initial, size = UInt32(MemoryLayout<T>.size)
    let status = withUnsafeMutablePointer(to: &result) {
        AudioObjectGetPropertyData(id, &a, 0, nil, &size, $0)
    }
    guard status == noErr, size == MemoryLayout<T>.size else { throw Stop("HAL read failed, OSStatus \(status)") }
    return result
}

func output() throws -> AudioObjectID {
    try read(AudioObjectID(kAudioObjectSystemObject), kAudioHardwarePropertyDefaultOutputDevice, AudioObjectID(0))
}

func frames(_ id: AudioObjectID) throws -> UInt32 {
    try read(id, kAudioDevicePropertyBufferFrameSize, UInt32(0))
}

func request(_ id: AudioObjectID, _ count: UInt32) throws {
    if try frames(id) == count { return }
    var a = address(kAudioDevicePropertyBufferFrameSize), value = count
    let status = AudioObjectSetPropertyData(id, &a, 0, nil, 4, &value)
    guard status == noErr else { throw Stop("HAL request failed, OSStatus \(status)") }
    for _ in 0..<100 {
        if try frames(id) == count { return }
        usleep(20_000)
    }
    throw Stop("Could not confirm \(count) frames")
}

func tone(_ rate: Int) throws -> AVAudioPCMBuffer {
    guard let format = AVAudioFormat(standardFormatWithSampleRate: Double(rate), channels: 2),
          let pcm = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(rate)) else {
        throw Stop("PCM allocation failed")
    }
    pcm.frameLength = pcm.frameCapacity
    for i in 0..<rate {
        let t = Double(i) * 2 * .pi * 997 / Double(rate)
        pcm.floatChannelData![0][i] = Float(0.005 * sin(t))
        pcm.floatChannelData![1][i] = Float(0.005 * cos(t))
    }
    return pcm
}

final class Counters: Sendable {
    let renders = Atomic<Int>(0)
    let wrong = Atomic<Int>(0)
    let stop = Atomic<Bool>(false)
}

func run(_ seconds: Int) throws {
    let id = try output()
    let saved = try frames(id)
    guard try read(id, kAudioDevicePropertyTransportType, UInt32(0)) == kAudioDeviceTransportTypeBuiltIn,
          try read(id, kAudioDevicePropertyNominalSampleRate, Double(0)) == 44100,
          try read(id, kAudioDevicePropertyDeviceIsRunningSomewhere, UInt32(1)) == 0 else {
        throw Stop("Select idle built-in output at 44,100 Hz in Audio MIDI Setup and stop other playback.")
    }
    let state = Counters()
    let signals = [SIGINT, SIGTERM, SIGHUP].map { number in
        signal(number, SIG_IGN)
        let source = DispatchSource.makeSignalSource(signal: number, queue: .global())
        source.setEventHandler { state.stop.store(true, ordering: .relaxed) }
        source.resume()
        return source
    }
    defer { for source in signals { source.cancel() } }
    print("Device \(id), nominal 44100 Hz, initial buffer \(saved)")
    fflush(stdout)
    let outcome = Result<Void, Error> {
        try request(id, 128)
        let pcm = try tone(44100)
        let engine = AVAudioEngine()
        let player = AVAudioPlayerNode()
        engine.attach(player)
        let mixer = engine.mainMixerNode
        try engine.connectNode(player, to: mixer, format: pcm.format)
        player.scheduleBuffer(pcm, at: nil, options: [.loops])
        let token = mixer.withAUAudioUnit { unit in
            unit.token(byAddingRenderObserver: { flags, _, count, _ in
                guard flags.contains(.unitRenderAction_PreRender) else { return }
                state.renders.wrappingAdd(1, ordering: .relaxed)
                if count != 128 { state.wrong.wrappingAdd(1, ordering: .relaxed) }
            })
        }
        defer {
            player.stop()
            engine.stop()
            mixer.withAUAudioUnit { $0.removeRenderObserver(token) }
        }
        try engine.start()
        try player.playAudio()
        let end = ContinuousClock.now + .seconds(seconds)
        var last = 0
        while ContinuousClock.now < end && !state.stop.load(ordering: .relaxed) {
            usleep(1_000_000)
            let total = state.renders.load(ordering: .relaxed)
            guard engine.isRunning, player.isPlaying, try output() == id, try frames(id) == 128,
                  engine.outputNode.outputFormat(forBus: 0).sampleRate == 44100,
                  total > last, state.wrong.load(ordering: .relaxed) == 0 else {
                throw Stop("Route, clock or render quantum changed")
            }
            last = total
            print(Date(), "44100 Hz, 128 frames, mixer calls", total)
            fflush(stdout)
        }
    }
    try request(id, saved)
    print("Restored \(saved) frames on device \(id)")
    try outcome.get()
}

@main enum Source {
    static func main() {
        do {
            let args = Array(CommandLine.arguments.dropFirst())
            if args == ["--self-test"] {
                let wave = try tone(44100)
                let ch = wave.floatChannelData!
                for i in 0..<44100 {
                    guard abs(hypot(ch[0][i], ch[1][i])-0.005) < 1e-8 else { throw Stop("Amplitude") }
                }
                print("Verified 44100 quadrature frames without opening a device")
            } else if args.count == 2, args[0] == "--play", let length = Int(args[1]), (1...3600).contains(length) {
                try run(length)
            } else { throw Stop("Use --self-test or --play SECONDS (1 through 3600)") }
        } catch {
            FileHandle.standardError.write(Data("\(error)\n".utf8))
            exit(1)
        }
    }
}
