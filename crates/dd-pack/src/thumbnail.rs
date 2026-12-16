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

/// Decodes a PNG file and returns a 64 x 64 PNG thumbnail of it, and the source size.
///
/// # Errors
/// Fails when the file is not a readable PNG.
pub fn of_png(path: &Path) -> Result<(Vec<u8>, (u32, u32)), ThumbnailError> {
    let mut decoder = png::Decoder::new(BufReader::new(File::open(path)?));
    decoder.set_transformations(png::Transformations::EXPAND | png::Transformations::STRIP_16);
    let mut reader = decoder.read_info()?;
    let mut buffer = vec![0; reader.output_buffer_size().unwrap_or(0)];
    let info = reader.next_frame(&mut buffer)?;
    let (width, height) = (info.width, info.height);
    let rgba = to_rgba(&buffer[..info.buffer_size()], info.color_type)?;
    Ok((encode(&shrink(&rgba, width, height))?, (width, height)))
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

/// Box-filters an RGBA image into a 64 x 64 square, keeping its proportions.
fn shrink(rgba: &[u8], width: u32, height: u32) -> Vec<u8> {
    let side = SIZE as usize;
    let src_w = usize::try_from(width).unwrap_or(0).max(1);
    let src_h = usize::try_from(height).unwrap_or(0).max(1);
    let longest = src_w.max(src_h);
    // Rounded to the nearest pixel, at least one.
    let out_w = ((src_w * side + longest / 2) / longest).clamp(1, side);
    let out_h = ((src_h * side + longest / 2) / longest).clamp(1, side);
    let (left, top) = ((side - out_w) / 2, (side - out_h) / 2);
    let mut out = vec![0_u8; side * side * 4];
    for ty in 0..out_h {
        let y_from = ty * src_h / out_h;
        let y_to = ((ty + 1) * src_h / out_h).max(y_from + 1);
        for tx in 0..out_w {
            let x_from = tx * src_w / out_w;
            let x_to = ((tx + 1) * src_w / out_w).max(x_from + 1);
            // Average with alpha weighting, so transparent pixels do not darken edges.
            let mut sums = [0_u64; 4];
            let mut count = 0_u64;
            for y in y_from..y_to {
                for x in x_from..x_to {
                    let pixel = &rgba[(y * src_w + x) * 4..][..4];
                    let alpha = u64::from(pixel[3]);
                    for channel in 0..3 {
                        sums[channel] += u64::from(pixel[channel]) * alpha;
                    }
                    sums[3] += alpha;
                    count += 1;
                }
            }
            let at = ((top + ty) * side + left + tx) * 4;
            let to_byte = |value: Option<u64>| u8::try_from(value.unwrap_or(0)).unwrap_or(u8::MAX);
            if sums[3] > 0 {
                for channel in 0..3 {
                    out[at + channel] = to_byte(sums[channel].checked_div(sums[3]));
                }
                out[at + 3] = to_byte(sums[3].checked_div(count));
            }
        }
    }
    out
}

fn encode(rgba: &[u8]) -> Result<Vec<u8>, ThumbnailError> {
    let mut bytes = Vec::new();
    {
        let mut encoder = png::Encoder::new(&mut bytes, SIZE, SIZE);
        encoder.set_color(png::ColorType::Rgba);
        encoder.set_depth(png::BitDepth::Eight);
        let mut writer = encoder.write_header()?;
        writer.write_image_data(rgba)?;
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
    fn shrinks_into_a_centred_square() {
        // A 4 x 2 opaque red image becomes a 64 x 32 band in the middle of the square.
        let red: Vec<u8> = (0..8).flat_map(|_| [255, 0, 0, 255]).collect();
        let out = shrink(&red, 4, 2);
        let at = |x: u32, y: u32| &out[((y * SIZE + x) * 4) as usize..][..4];
        assert_eq!(at(0, 0), [0, 0, 0, 0]);
        assert_eq!(at(10, 32), [255, 0, 0, 255]);
    }
}
