use aether_prometheus::laboratory::History;
pub struct Random(pub u64);
impl Random {
    pub fn draw(&mut self, n: u64) -> usize {
        self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        ((self.0 >> 32) % n) as usize
    }
}

pub struct World {
    pub shape: usize,
    pub kind: usize,
    pub delay: usize,
    pub gain: i64,
    pub offset: i64,
}

impl World {
    pub fn generate(r: &mut Random) -> Self {
        let shape = r.draw(6);
        let kind = match r.draw(10) { 0..=4 => 0, 5..=8 => 1, _ => 2 };
        Self { shape, kind, delay: r.draw(3), gain: [-2,-1,1,2][r.draw(4)], offset: r.draw(5) as i64 }
    }

    pub fn step(&self, memory: &mut [i64; 2], x: i64) -> i64 {
        let f = |v: i64| match self.shape {
            0 => v*v + 1,
            1 => (v*v - 1).abs(),
            2 => v*v*v,
            3 => v*v - v,
            4 => v*v + v,
            _ => v*v - 1,
        };
        let response = match self.kind {
            0 => f(x),
            1 => f(f(x)),
            _ => (x + self.offset).rem_euclid(5) - 2,
        };
        let echo = if self.delay == 0 { 0 } else { self.gain * memory[self.delay-1] };
        *memory = [x, memory[0]];
        response + echo
    }

    pub fn read(&self, h: History) -> i64 {
        let mut state = [0; 2];
        h.map(|x| self.step(&mut state, x))[2]
    }
}

