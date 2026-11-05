//! Uniform spatial hash grid (rebuilt every tick) for AOI, aggro and AoE queries.

pub const CELL: f32 = 400.0;

pub struct Grid {
    pub cols: i32,
    pub rows: i32,
    pub cells: Vec<Vec<u32>>,
}

impl Grid {
    pub fn new(w: f32, h: f32) -> Grid {
        let cols = (w / CELL).ceil() as i32 + 1;
        let rows = (h / CELL).ceil() as i32 + 1;
        Grid { cols, rows, cells: (0..cols * rows).map(|_| Vec::new()).collect() }
    }

    pub fn clear(&mut self) {
        for c in self.cells.iter_mut() {
            c.clear();
        }
    }

    #[inline]
    pub fn cell_of(&self, x: f32, y: f32) -> (i32, i32) {
        (((x / CELL) as i32).clamp(0, self.cols - 1), ((y / CELL) as i32).clamp(0, self.rows - 1))
    }

    #[inline]
    pub fn idx(&self, x: f32, y: f32) -> usize {
        let (cx, cy) = self.cell_of(x, y);
        (cy * self.cols + cx) as usize
    }

    #[inline]
    pub fn insert(&mut self, x: f32, y: f32, id: u32) {
        let i = self.idx(x, y);
        self.cells[i].push(id);
    }

    /// Ids in all cells overlapping the square [x-r, x+r]×[y-r, y+r] (caller filters by real distance).
    pub fn query(&self, x: f32, y: f32, r: f32, out: &mut Vec<u32>) {
        let (x0, y0) = self.cell_of(x - r, y - r);
        let (x1, y1) = self.cell_of(x + r, y + r);
        for cy in y0..=y1 {
            for cx in x0..=x1 {
                out.extend_from_slice(&self.cells[(cy * self.cols + cx) as usize]);
            }
        }
    }

    /// Mark cells within `r` of (x,y) in a bool map of the same layout.
    pub fn mark(&self, x: f32, y: f32, r: f32, map: &mut [bool]) {
        let (x0, y0) = self.cell_of(x - r, y - r);
        let (x1, y1) = self.cell_of(x + r, y + r);
        for cy in y0..=y1 {
            for cx in x0..=x1 {
                map[(cy * self.cols + cx) as usize] = true;
            }
        }
    }
}

/// FNV-1a 64 — cheap hash for change detection of serialized entity state.
#[inline]
pub fn fnv(s: &str) -> u64 {
    let mut h: u64 = 0xcbf29ce484222325;
    for b in s.as_bytes() {
        h ^= *b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    h
}
