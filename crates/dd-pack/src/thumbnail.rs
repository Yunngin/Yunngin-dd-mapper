//! The 64 x 64 thumbnails Dungeondraft shows in its asset browser.
//!
//! A thumbnail lives at `thumbnails/<md5 of the asset's res:// path>.png` inside the pack.
//! The image is shrunk with a box filter (an average over each block of source pixels),
//! which stays sharp for the very large building images, and centred on a transparent square.

use std::fs::File;
use std::io::BufReader;
use std::path::Path;

use md5::{Digest, Md5};
use thiserror::Error;

pub const SIZE: u32 = 64;

#[derive(Debug, Error)]
pub enum ThumbnailError {
    #[error("cannot read the image: {0}")]
    Decode(#[from] png::DecodingError),
    #[error("cannot write the thumbnail: {0}")]
    Encode(#[from] png::EncodingError),
    #[error("cannot open the image: {0}")]
    Io(#[from] std::io::Error),
    #[error("unsupported PNG color type {0:?}")]
    ColorType(png::ColorType),
}

/// File name of the thumbnail of `res_path`, as Dungeondraft names it.
#[must_use]
pub fn file_name(res_path: &str) -> String {
    use std::fmt::Write as _;
    let digest = Md5::digest(res_path.as_bytes());
    let mut name = digest.iter().fold(String::new(), |mut hex, byte| {
        let _ = write!(hex, "{byte:02x}");
        hex
    });
    name.push_str(".png");
    name
}

/// An RGBA image, 8 bits per channel.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Rgba {
    pub width: u32,
    pub height: u32,
    pub pixels: Vec<u8>,
}

/// Decodes a PNG file into RGBA.
///
/// # Errors
/// Fails when the file is not a readable PNG.
pub fn decode(path: &Path) -> Result<Rgba, ThumbnailError> {
    let mut decoder = png::Decoder::new(BufReader::new(File::open(path)?));
    decoder.set_transformations(png::Transformations::EXPAND | png::Transformations::STRIP_16);
    let mut reader = decoder.read_info()?;
    let mut buffer = vec![0; reader.output_buffer_size().unwrap_or(0)];
    let info = reader.next_frame(&mut buffer)?;
    Ok(Rgba {
        width: info.width,
        height: info.height,
        pixels: to_rgba(&buffer[..info.buffer_size()], info.color_type)?,
    })
}

/// Decodes a PNG file and returns a 64 x 64 PNG thumbnail of it, and the source size.
///
/// # Errors
/// Fails when the file is not a readable PNG.
pub fn of_png(path: &Path) -> Result<(Vec<u8>, (u32, u32)), ThumbnailError> {
    let image = decode(path)?;
    Ok((of_image(&image)?, (image.width, image.height)))
}

/// A 64 x 64 PNG thumbnail of an image, centred on a transparent square.
///
/// # Errors
/// Fails when the thumbnail cannot be encoded.
pub fn of_image(image: &Rgba) -> Result<Vec<u8>, ThumbnailError> {
    let side = SIZE as usize;
    let src_w = usize::try_from(image.width).unwrap_or(0).max(1);
    let src_h = usize::try_from(image.height).unwrap_or(0).max(1);
    let longest = src_w.max(src_h);
    // Rounded to the nearest pixel, at least one.
    let out_w = ((src_w * side + longest / 2) / longest).clamp(1, side);
    let out_h = ((src_h * side + longest / 2) / longest).clamp(1, side);
    let small = resize(image, out_w, out_h);
    let (left, top) = ((side - out_w) / 2, (side - out_h) / 2);
    let mut square = vec![0_u8; side * side * 4];
    for row in 0..out_h {
        let from = row * out_w * 4;
        let to = ((top + row) * side + left) * 4;
        square[to..to + out_w * 4].copy_from_slice(&small.pixels[from..from + out_w * 4]);
    }
    encode(&Rgba {
        width: SIZE,
        height: SIZE,
        pixels: square,
    })
}

/// Shrinks an image by `factor` (0 < factor < 1) with a box filter.
///
/// # Errors
/// Never fails today; kept fallible for other filters.
pub fn scale(image: &Rgba, factor: f64) -> Result<Rgba, ThumbnailError> {
    #[allow(
        clippy::cast_possible_truncation,
        clippy::cast_sign_loss,
        reason = "image sides times a factor below 1: small, positive whole numbers"
    )]
    let target = |length: u32| -> usize { ((f64::from(length) * factor).round() as usize).max(1) };
    Ok(resize(image, target(image.width), target(image.height)))
}

/// Box-filters an image to `out_w` x `out_h`, averaging with alpha weighting so that
/// transparent pixels do not darken edges.
fn resize(image: &Rgba, out_w: usize, out_h: usize) -> Rgba {
    let src_w = usize::try_from(image.width).unwrap_or(0).max(1);
    let src_h = usize::try_from(image.height).unwrap_or(0).max(1);
    let mut out = vec![0_u8; out_w * out_h * 4];
    for ty in 0..out_h {
        let y_from = ty * src_h / out_h;
        let y_to = ((ty + 1) * src_h / out_h).max(y_from + 1);
        for tx in 0..out_w {
            let x_from = tx * src_w / out_w;
            let x_to = ((tx + 1) * src_w / out_w).max(x_from + 1);
            let mut sums = [0_u64; 4];
            let mut count = 0_u64;
            for y in y_from..y_to {
                for x in x_from..x_to {
                    let pixel = &image.pixels[(y * src_w + x) * 4..][..4];
                    let alpha = u64::from(pixel[3]);
                    for channel in 0..3 {
                        sums[channel] += u64::from(pixel[channel]) * alpha;
                    }
                    sums[3] += alpha;
                    count += 1;
                }
            }
            let at = (ty * out_w + tx) * 4;
            let to_byte = |value: Option<u64>| u8::try_from(value.unwrap_or(0)).unwrap_or(u8::MAX);
            if sums[3] > 0 {
                for channel in 0..3 {
                    out[at + channel] = to_byte(sums[channel].checked_div(sums[3]));
                }
                out[at + 3] = to_byte(sums[3].checked_div(count));
            }
        }
    }
    Rgba {
        width: u32::try_from(out_w).unwrap_or(u32::MAX),
        height: u32::try_from(out_h).unwrap_or(u32::MAX),
        pixels: out,
    }
}

fn to_rgba(data: &[u8], color: png::ColorType) -> Result<Vec<u8>, ThumbnailError> {
    Ok(match color {
        png::ColorType::Rgba => data.to_vec(),
        png::ColorType::Rgb => data
            .chunks_exact(3)
            .flat_map(|p| [p[0], p[1], p[2], 255])
            .collect(),
        png::ColorType::GrayscaleAlpha => data
            .chunks_exact(2)
            .flat_map(|p| [p[0], p[0], p[0], p[1]])
            .collect(),
        png::ColorType::Grayscale => data.iter().flat_map(|&g| [g, g, g, 255]).collect(),
        other @ png::ColorType::Indexed => return Err(ThumbnailError::ColorType(other)),
    })
}

/// Encodes an RGBA image as PNG.
///
/// # Errors
/// Fails when the encoder fails.
pub fn encode(image: &Rgba) -> Result<Vec<u8>, ThumbnailError> {
    let mut bytes = Vec::new();
    {
        let mut encoder = png::Encoder::new(&mut bytes, image.width, image.height);
        encoder.set_color(png::ColorType::Rgba);
        encoder.set_depth(png::BitDepth::Eight);
        encoder.set_compression(png::Compression::High);
        let mut writer = encoder.write_header()?;
        writer.write_image_data(&image.pixels)?;
    }
    Ok(bytes)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn names_thumbnails_like_dungeondraft() {
        // Measured on a pack built by Dungeondraft (Scifi Med Pack, Zer0 - G).
        assert_eq!(
            file_name("res://packs/pMGABI35/textures/objects/med_lamp_1.png"),
            "0242224000f27fbbac9b7c3ef077a533.png"
        );
    }

    #[test]
    fn scales_by_a_factor_with_a_box_filter() {
        // A 4 x 2 image, left half red and right half blue, shrunk by half to 2 x 1.
        let pixels: Vec<u8> = (0..8)
            .flat_map(|i| {
                if i % 4 < 2 {
                    [255, 0, 0, 255]
                } else {
                    [0, 0, 255, 255]
                }
            })
            .collect();
        let image = Rgba {
            width: 4,
            height: 2,
            pixels,
        };
        let half = scale(&image, 0.5).unwrap();
        assert_eq!((half.width, half.height), (2, 1));
        assert_eq!(half.pixels, [255, 0, 0, 255, 0, 0, 255, 255]);
    }

    #[test]
    fn transparent_pixels_do_not_darken_edges() {
        // Opaque white next to fully transparent black averages to half-transparent white.
        let image = Rgba {
            width: 2,
            height: 1,
            pixels: vec![255, 255, 255, 255, 0, 0, 0, 0],
        };
        assert_eq!(scale(&image, 0.5).unwrap().pixels, [255, 255, 255, 127]);
    }
}
