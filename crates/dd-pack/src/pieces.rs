//! Finds the separate objects drawn in one image.
//!
//! Some prop sets draw an arrangement in one file: three crates, a pile of barrels, a row
//! of bollards. Sizing such an image as a whole shrinks every object in it, so the size is
//! measured on the largest piece instead.

use crate::thumbnail::Rgba;

/// Pixels are grouped into blocks this many pixels wide; gaps narrower than a block join.
const BLOCK: u32 = 4;
/// A pixel counts as drawn when its alpha is above this.
const ALPHA: u8 = 16;
/// A largest piece at least this share of everything drawn counts as all of it: loose
/// debris or a detached chip does not resize an object.
const WHOLE: f64 = 0.9;

/// The longest side, in pixels, of the largest separate piece of the image (the one
/// covering the most blocks), or of everything drawn when it is one object. Transparent
/// margins are never counted; an image with nothing drawn measures its full size.
#[must_use]
pub fn largest_piece(image: &Rgba) -> u32 {
    let whole = image.width.max(image.height);
    let columns = image.width.div_ceil(BLOCK) as usize;
    let rows = image.height.div_ceil(BLOCK) as usize;
    if columns == 0
        || rows == 0
        || image.pixels.len() < image.width as usize * image.height as usize * 4
    {
        return whole;
    }
    let mut drawn = vec![false; columns * rows];
    let width = image.width as usize;
    for (index, pixel) in image.pixels.chunks_exact(4).enumerate() {
        if pixel[3] > ALPHA {
            let (x, y) = (index % width, index / width);
            drawn[(y / BLOCK as usize) * columns + x / BLOCK as usize] = true;
        }
    }
    let mut seen = vec![false; drawn.len()];
    let mut best: Option<(usize, usize)> = None; // (blocks, longest side in blocks)
    let (mut all_left, mut all_right, mut all_top, mut all_bottom) = (usize::MAX, 0, usize::MAX, 0);
    let mut stack = Vec::new();
    for start in 0..drawn.len() {
        if !drawn[start] || seen[start] {
            continue;
        }
        seen[start] = true;
        stack.push(start);
        let (mut count, mut left, mut right, mut top, mut bottom) =
            (0, usize::MAX, 0, usize::MAX, 0);
        while let Some(at) = stack.pop() {
            count += 1;
            let (x, y) = (at % columns, at / columns);
            left = left.min(x);
            right = right.max(x);
            top = top.min(y);
            bottom = bottom.max(y);
            for ny in y.saturating_sub(1)..=(y + 1).min(rows - 1) {
                for nx in x.saturating_sub(1)..=(x + 1).min(columns - 1) {
                    let next = ny * columns + nx;
                    if drawn[next] && !seen[next] {
                        seen[next] = true;
                        stack.push(next);
                    }
                }
            }
        }
        all_left = all_left.min(left);
        all_right = all_right.max(right);
        all_top = all_top.min(top);
        all_bottom = all_bottom.max(bottom);
        let side = (right - left + 1).max(bottom - top + 1);
        if best.is_none_or(|(most, _)| count > most) {
            best = Some((count, side));
        }
    }
    let Some((_, side)) = best else {
        return whole;
    };
    let pixels =
        |blocks: usize| u32::try_from(blocks).map_or(whole, |b| b.saturating_mul(BLOCK).min(whole));
    let piece = pixels(side);
    let drawn_side = pixels((all_right - all_left + 1).max(all_bottom - all_top + 1));
    if f64::from(piece) >= WHOLE * f64::from(drawn_side) {
        drawn_side
    } else {
        piece
    }
}

#[cfg(test)]
mod tests {
    use super::largest_piece;
    use crate::thumbnail::Rgba;

    fn image(width: u32, height: u32, boxes: &[(u32, u32, u32, u32)]) -> Rgba {
        let mut pixels = vec![0; (width * height * 4) as usize];
        for &(x0, y0, w, h) in boxes {
            for y in y0..y0 + h {
                for x in x0..x0 + w {
                    pixels[((y * width + x) * 4 + 3) as usize] = 255;
                }
            }
        }
        Rgba {
            width,
            height,
            pixels,
        }
    }

    #[test]
    fn one_object_is_measured_without_its_margins() {
        assert_eq!(largest_piece(&image(100, 60, &[(0, 0, 100, 60)])), 100);
        assert_eq!(largest_piece(&image(100, 60, &[(12, 12, 80, 40)])), 80);
    }

    #[test]
    fn three_crates_in_a_column_measure_one_crate() {
        let crates = image(
            100,
            340,
            &[(0, 0, 100, 100), (0, 120, 100, 100), (0, 240, 100, 100)],
        );
        assert_eq!(largest_piece(&crates), 100);
    }

    #[test]
    fn the_largest_piece_wins_and_small_debris_is_ignored() {
        let mixed = image(
            400,
            200,
            &[(0, 0, 200, 200), (260, 20, 60, 60), (340, 20, 60, 60)],
        );
        assert_eq!(largest_piece(&mixed), 200);
        let chipped = image(200, 200, &[(0, 10, 190, 190), (192, 0, 8, 8)]);
        assert_eq!(largest_piece(&chipped), 200);
    }

    #[test]
    fn an_empty_image_is_measured_whole() {
        assert_eq!(largest_piece(&image(50, 30, &[])), 50);
    }
}
