#!/usr/bin/env swift

import AppKit

let iconsetPath = "/tmp/VidCrunch.iconset"
let icnsPath = "/Users/ogasayukiya/projects/vid_cranch/VidCrunch.icns"

try? FileManager.default.removeItem(atPath: iconsetPath)
try FileManager.default.createDirectory(atPath: iconsetPath, withIntermediateDirectories: true)

let sizes: [(String, CGFloat)] = [
    ("icon_16x16", 16),
    ("icon_16x16@2x", 32),
    ("icon_32x32", 32),
    ("icon_32x32@2x", 64),
    ("icon_128x128", 128),
    ("icon_128x128@2x", 256),
    ("icon_256x256", 256),
    ("icon_256x256@2x", 512),
    ("icon_512x512", 512),
    ("icon_512x512@2x", 1024),
]

for (name, size) in sizes {
    let image = NSImage(size: NSSize(width: size, height: size))
    image.lockFocus()

    // macOS HIG: icon content ~80% of canvas
    let padding = size * 0.1
    let iconSize = size * 0.8
    let iconRect = NSRect(x: padding, y: padding, width: iconSize, height: iconSize)
    let cornerRadius = iconSize * 0.22
    let path = NSBezierPath(roundedRect: iconRect, xRadius: cornerRadius, yRadius: cornerRadius)

    // Background gradient: orange -> red
    let gradient = NSGradient(
        starting: NSColor(red: 1.0, green: 0.55, blue: 0.1, alpha: 1.0),
        ending: NSColor(red: 0.85, green: 0.2, blue: 0.1, alpha: 1.0)
    )!
    gradient.draw(in: path, angle: -90)

    // Film icon (white)
    let filmSize = iconSize * 0.55
    let filmConfig = NSImage.SymbolConfiguration(pointSize: filmSize, weight: .medium)
    if let film = NSImage(systemSymbolName: "film.fill", accessibilityDescription: nil)?
        .withSymbolConfiguration(filmConfig) {

        let fw = film.size.width
        let fh = film.size.height
        let fx = padding + (iconSize - fw) / 2
        let fy = padding + (iconSize - fh) / 2 - iconSize * 0.02

        // Draw white film symbol
        let tinted = NSImage(size: film.size)
        tinted.lockFocus()
        NSColor.white.set()
        film.draw(in: NSRect(x: 0, y: 0, width: fw, height: fh), from: .zero, operation: .sourceOver, fraction: 1.0)
        NSRect(x: 0, y: 0, width: fw, height: fh).fill(using: .sourceAtop)
        tinted.unlockFocus()

        tinted.draw(
            in: NSRect(x: fx, y: fy, width: fw, height: fh),
            from: .zero,
            operation: .sourceOver,
            fraction: 1.0
        )

        // Clamp emoji inside the film symbol
        let emojiSize = filmSize * 0.45
        let emoji = "🗜️" as NSString
        let font = NSFont.systemFont(ofSize: emojiSize)
        let attrs: [NSAttributedString.Key: Any] = [.font: font]
        let emojiRect = emoji.boundingRect(with: NSSize(width: 500, height: 500), options: [], attributes: attrs)
        let ex = fx + (fw - emojiRect.width) / 2
        let ey = fy + (fh - emojiRect.height) / 2 + fh * 0.06
        emoji.draw(at: NSPoint(x: ex, y: ey), withAttributes: attrs)
    }

    image.unlockFocus()

    guard let tiff = image.tiffRepresentation,
          let bitmap = NSBitmapImageRep(data: tiff),
          let png = bitmap.representation(using: .png, properties: [:]) else {
        print("Failed to create \(name)")
        continue
    }

    let filePath = "\(iconsetPath)/\(name).png"
    try png.write(to: URL(fileURLWithPath: filePath))
    print("Created \(name) (\(Int(size))x\(Int(size)))")
}

print("Converting to icns...")
let process = Process()
process.executableURL = URL(fileURLWithPath: "/usr/bin/iconutil")
process.arguments = ["-c", "icns", iconsetPath, "-o", icnsPath]
try process.run()
process.waitUntilExit()

if process.terminationStatus == 0 {
    print("Done! Icon saved to \(icnsPath)")
} else {
    print("iconutil failed")
}
