import AppKit
for path in CommandLine.arguments.dropFirst() {
 guard let img = NSImage(contentsOfFile: path) else { print("cannot load \(path)"); continue }
 let w = Int(img.size.width * 2), h = Int(img.size.height * 2)
 let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
 NSGraphicsContext.saveGraphicsState()
 NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
 img.draw(in: NSRect(x:0,y:0,width:w,height:h))
 NSGraphicsContext.restoreGraphicsState()
 let out = (path as NSString).deletingPathExtension + ".png"
 try rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath:out))
 print(out)
}
